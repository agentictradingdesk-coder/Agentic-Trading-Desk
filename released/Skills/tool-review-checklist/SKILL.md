---
name: tool-review-checklist
description: The one checklist every review of a volat-agent tool must fill in, item by item, with evidence. Covers scope, real inputs, ANY coins and ANY dates, full-population runs, speed and memory, shared libraries, independent correctness, look-ahead, meaning, reuse without recoding, safe operation, input admission, tamper-evident runs and run identity, clocks of missing values, downstream fit and release. Use it for every design, code, acceptance or release review of any tool (detector, grading, context, profile, cause, situations, producers, readers, pipelines), by any inside or outside seat, even if the request only says "review X", "check this tool", "is it done" or "can we close it".
---

# Tool review checklist — V2 (STRATEGY/LEAD, 25 Oct 2026 12:36Z; V1 07:34Z)

V2, on the owner's rule of 25 Oct (one side builds, the other reviews, both sign off), adds 21 items (B4, B5, C7, E6, F4, G5-G8, H3-H5, K4-K6, L2, M5-M7, N3, N4) for the faults the 25 Oct reviews found
after arithmetic had already passed, and step 6 below. No V1 item was removed or renumbered; a V1 table (44 rows) is completed by adding
the 21 new rows (65 in all). D "25Oct Rn" = research-tool-design rule n; T "kit n" = research-tool-testing 25 Oct test kit row n.

The owner asked for one checklist that goes through every point a tool should have. Why: on 25 Oct the grading, Context, Profile and Cause tools were each
"closed" on small cases, yet none had run on a full real population, handled coins that were not listed yet, or shown the shared
library speed-up. Each review checked what its author offered, not what a tool must have. This checklist makes every review ask
every question.

Authoritative file: `${HOME_DIR}/.claude/skills/tool-review-checklist/SKILL.md`. Codex reads it through the link
`${HOME_DIR}/.agents/skills/tool-review-checklist`. The detail behind each item stays in `research-tool-design` (D) and
`research-tool-testing` (T); the section is cited per item. This checklist adds no new requirement; it stops reviews from skipping one.

## How to review
1. Name the exact tool version: code and settings sha16s, README version, release record. Review nothing that is not pinned.
2. Answer EVERY item below with one verdict and its evidence:
   - PASS: evidence attached (file:line, receipt path + sha16, or the command you ran and its output).
   - FAIL: what is wrong, the smallest fix, and the test that fails before and passes after.
   - NOT_PROVEN: nobody has shown it yet. Never written as PASS, never hidden as a "limitation".
   - NOT_APPLICABLE: only with a one-line reason tied to the tool's declared scope.
3. Verdict first: READY only when every required item is PASS or NOT_APPLICABLE. Otherwise NOT READY, with the FAIL and NOT_PROVEN
   items listed smallest fix first.
4. Run checks yourself where the item asks for it, inside the data and machine rules: no March 2026+ data, no outcome columns unless the
   tool's scope needs them, nice 10, the team's process budget, never a full-population job without the run gate's GO.
   Since 25 Oct: reviewers run small checks only (planted fixtures, one day, a few events); the one final full-population set is run
   once by the assigned checker (LEAD's combined run) and reviewers read its receipts; numeric work goes through
   `team/RESEARCH/LEAD/tools/slots_v1.py run <agent> <n> -- <command>` (at most 8 numeric workers team-wide).
5. Write `REVIEW_<tool>_<version>_<seat>.md` with the verdict line first, plus the filled table
   (`item, verdict, evidence, fix`) as a TSV beside it. Plain words; the owner reads the verdict and the fix list.
6. Order the report (V2): (a) real faults first, worst first, each with severity, the failing test (fails now, passes after) and the
   smallest fix; (b) paperwork separately: stale README/pins/briefs, wording; (c) evidence gates still NOT_PROVEN with their owner.
   The builder's own filled checklist is evidence, not a verdict: re-derive every item and add a table of items where you disagree.
   Run the 25 Oct test kit (research-tool-testing) on the exact candidate; it is the fastest way to fill the V2 items.

## The checklist

### A. Scope (D: Scope; Delivery contract)
- A1 A Scope section exists: purpose and user, in scope, out of scope, what success means; the next stage that consumes the output is named.
- A2 Software correctness, meaning proof, integration and sign-off are reported as separate verdicts; nothing claims more than its evidence.

### B. Real inputs (D: Start here; 0c; 0d(a))
- B1 Every input is bound to a registered metric or store, read through its ONE canonical reader, with units, clock and missing-value meaning.
- B2 No invented fields and no second reader; a missing source is named as a gap.
- B3 Values already stored are read, not recomputed.
- B4 One admission function: every input path (settings series, triggers, event lists, unit sources, cost/exit registries, any other
   entry) passes the same card/store/scope/unit/build admission before any read or write. Evidence: a REBUILD and a PARKED card offered
   through each path refuse before any reader call; an admitted card still runs. (D: 25Oct R2; T: kit 2)
- B5 Event identity binds every field an upstream stage used (coin, time, side, onset_t, trigger); exact values are validated before
   any int(). A changed onset or trigger, a fractional time or side, refuses; an identical subset passes. (D: 25Oct R10; T: kit 10)

### C. Any coins, any dates (D: Population selection; T: Population selectors)
- C1 One public command takes one coin, a coin set, a named group or the whole roster, and any date range, with no code or adapter edits.
- C2 Tested on: a single coin, a multi-coin set, all roster coins, and a changed date range, through the same command.
- C3 Coin-days before a coin was listed are marked NOT_LISTED; a coin missing from a source and data holes are marked UNKNOWN or HOLE,
   never dropped silently, never zero.
- C4 Window edges: warm-up history before the first day, and any forward support after the last day, are declared; reads into
   sealed months are refused, and edge events whose support is sealed are marked unavailable instead of read.
- C5 A zero-event selection is valid; invalid coins or dates are refused with a reason.
- C6 Requested and observed coverage are both recorded; no silent clipping, sampling or size caps.
- C7 Windows, spans, forward support and read ranges are sized from each entity's effective settings (coin/exit overrides beat the
   base) plus the largest entry wait. Evidence: a coin override longer than the base is read to its own horizon. (D: 25Oct R9; T: kit 9)

### D. Full-population acceptance (T: Performance acceptance; Population selectors and complete-chain acceptance)
- D1 The intended full real workload is named (alarm, coins, dates, events, controls, outputs) and was actually run through the public command.
- D2 Event identities and counts in the output match the declared selection, checked independently.
- D3 For reusable research tools: a frozen diversity matrix (at least three different ideas, clocks and selections) ran on one unchanged release.
- D4 A small sample or prepared-input benchmark is never presented as full acceptance.

### E. Speed and resources (D: 0d(c), 0d(d); T: Performance acceptance)
- E1 A speed and memory budget for the full workload was written before implementation.
- E2 Measured on the full workload: cold preparation, warm computation, total wall time and peak memory, by phase where measurable.
- E3 The resource budget is respected (processes, threads, memory, disk-heavy jobs); parallel work only where a measured gain exists.
- E4 Batching keeps global event, wave and weight identities; serial, batched and parallel outputs agree where those modes exist.
- E5 A required speed or memory failure blocks closure; it is not a limitation.
- E6 Timing evidence is honest: the budget was written before measuring, taken from the best measured whole-job time with a stated
   margin, and never relaxed after a result; measured at normal disk priority (not taskpolicy -b, which slowed disk about 5.7x),
   nice 10, inside the slot cap; by phase; warm or cold cache stated; memory in bytes with GB or GiB named. (D: 25Oct R15; T: kit 15)

### F. Shared libraries (D: 0d(b), 0d(e); T: Shared-library acceptance)
- F1 Shared functions are imported from labcore (FUNCTIONS_V1 rows cited); no copied helper, no private reader or fast path per tool or alarm.
- F2 The shared read-once, cached, batched layer is used where the tool reads many partitions; the measured gain is shown against the
   previous version.
- F3 Caches have an explicit identity (source vintage, code, settings, coins, dates, clocks) and a tested invalidation.
- F4 Cache keys are the actual identity of each part read (its index sha16 and built/missing state), never a proxy token such as a
   roster hash. Evidence: change one metric part while the proxy stays fixed; the cache invalidates or refuses. (D: 25Oct R12; T: kit 12)

### G. Independent correctness (D: Start here 5-6; T: small test plan, pick checks by job)
- G1 An independent check that does not import the implementation, on real input, with expected answers frozen before outputs.
- G2 The checker was shown to fail on one deliberately corrupted answer.
- G3 Boundaries, signs, window edges and exact-versus-approximate equality are tested per the tool's job table.
- G4 UNKNOWN, NOT_APPLICABLE, non-reach and invalid input stay distinct states; typed comparisons are strict.
- G5 Absent vs malformed: "not built" is decided from canonical metadata (does the part/code exist), never by catching a broad
   exception. Evidence: an existing part missing its required field raises; a truly absent part is typed NOT_BUILT. (D: 25Oct R1; T: kit 1)
- G6 A refused computation publishes no number: every output derived from a refused part is empty with the reason (e.g. a trade above
   the cost table's size gives empty money + SIZE_REFUSED, not a net rebuilt from the finite parts). (D: 25Oct R8; T: kit 8)
- G7 Quality/knownness masking applies to every scope (coin AND market) and every read path: a finite value with a nonzero reason is
   unavailable everywhere. (D: 25Oct R13; T: kit 13)
- G8 The mutation result is reported as killed / survived / not found (never rounded up); every surviving mutant has a discriminating
   test or a written reason it is equivalent. (D: 25Oct R16; T: kit 16)

### H. Time and look-ahead (D: 0d(f), 0d(g))
- H1 Every written row carries as_of and known_at (plus window, onset, horizon or trade times where they apply).
- H2 Prefix, future-plant and join-guard checks pass, each with a mutant that fails; an outcome time never becomes an input clock.
- H3 Missingness has a clock: NO_ENTRY, unresolved path, NOPRICE and unavailable rows carry known_at = when the missingness became
   known (entry-window end, horizon end), never the alarm time F. (D: 25Oct R5; T: kit 5)
- H4 One declared decision cutoff applies to every input source; a value first known after it is refused for every source; each value
   keeps its real source clock (never relabelled as known at the cutoff). (D: 25Oct R6; T: kit 6)
- H5 A reader of year-table columns places column j at D0 + j x step, as lab3/asof.py does, pinned by a test; on one real day every
   stored known_at is <= that time. (D: 25Oct R6, LEAD L53; T: kit 6b)

### I. Meaning (D: 6b; T: pick checks by job)
- I1 Each output means what its catalogue or card says; checked on real cases, including a counterexample or ambiguous case.
- I2 Claims stay narrow: rule execution is not proof of the market phenomenon, a cause label is not causal proof, a fast run is not an edge.

### J. Reuse without recoding (D: Owner addendum; T: Trials must use the tool without recoding it)
- J1 A new supported input runs by configuration only, through the README's preparation path.
- J2 An independent operator ran a different real input using only the README; every undocumented step was recorded.
- J3 No per-idea engine fork, bespoke reader or hand-computed output counts as a run.

### K. Safe operation (D: Operational requirements)
- K1 Preflight refuses bad configuration, missing required inputs and prohibited data before expensive work, with reason codes.
- K2 Outputs publish as one atomic, checked run; an interrupted run never looks complete; reruns are safe.
- K3 The same inputs, settings and code give the same output bytes (telemetry excluded); a terminal receipt states the exit status.
- K4 A finished run is tamper-evident: the commit pins every output file (lab3 index, REASONS.txt, WORDS/*.txt, payload blocks, side
   files); every consumer, verify and "UP TO DATE" call ONE shared check (today `run_manifest_candidate.verify_committed`) that rehashes
   the actual bytes and decodes payloads through the canonical reader. Evidence: an edited WORDS or REASONS file, one flipped block
   byte, an added or removed file: consumer, verify and identical rerun all refuse with a code. (D: 25Oct R3; T: kit 3)
- K5 Run identity covers every imported module (transitive: readers, labcore, dispatcher), the release, every settings file and every
   configured file (custom cost tables, registries, lists); frozen at admission, rechecked before consume and before commit. Evidence:
   a changed imported module or configured file never yields UP TO DATE or a commit. (D: 25Oct R4; T: kit 4)
- K6 Preflight, before any expensive read and before any output (plan, catalog, staging): real calendar dates, first <= last, the
   caller window, list schemas (columns parsed), setting types (60.5 refused, never int()'d), finite and positive values,
   duplicate or conflicting rows. Every refusal is `REFUSED <CODE>`, exit 2, never a traceback. (D: 25Oct R7; T: kit 7)

### L. Downstream fit (D: Operational requirements 4; T: Pipeline)
- L1 At least one actual output of this tool was read by its real next stage; schema, clocks, units and UNKNOWN pass through unchanged.
- L2 The real downstream command refuses an upstream run that is not committed or fails the shared check (withheld, missing or failed
   commit) before returning any row; a selection wider than the upstream run's refuses instead of reading silent UNKNOWNs.
   (D: 25Oct R11; T: kit 11)

### M. Release (D: 0e, README manual, modification procedure)
- M1 The release record pins every module, setting and data vintage by sha16; the README matches this exact version.
- M2 The README covers purpose and limits, quick start, inputs, settings, execution, outputs, troubleshooting and release, with measured
   speed and the full-workload result.
- M3 Independent review was bound to the exact sha16s, by reviewers who are not the authors; no open MUST within scope.
- M4 Lessons and results were written to the learning loop; a missed deadline is recorded as missed.
- M5 Every sha16 and run id in the README and release notes equals a pin of the current release graph (a test checks it) and the
   quick-start run id reproduces; README, resolution notes, tester brief and builder checklist were recut with the code.
   (D: 25Oct R17; T: kit 17)
- M6 Process: each fix has a failing-before and a passing-after receipt on a small case; no agent ran a full-population job except the
   checker's one final set; builder and checker are different agents; one owner per file (claims row) and twins before edits; numeric
   work ran through slots_v1.py (at most 8 workers). (D: 25Oct R18)
- M7 The owner's loop (12:30Z): we code -> outside review -> we fix -> outside re-review on the recut release -> both teams sign off on
   the same sha16s. This item is PASS only when both teams' latest reviews name the same code sha16 with no open MUST. (D: 25Oct R19)

### N. Data law (D: 3a; team rules)
- N1 Sealed months are refused through law.py (tested); no March 2026+ market data or outcomes for research; no credentials.
- N2 Live parity is stated: whether the live recorder can produce every input at decision time, else research-only.
- N3 No date constant or date guard in tool code: an AST scan for day literals and date constants finds none (a name check is not
   enough); the window is the caller's setting; lab3/law.py inside the canonical reader is the only seal. (D: 25Oct R14; T: kit 14)
- N4 The caller window is enforced before EVERY file open, including forward-support files and the next day's file that holds the
   midnight bar (bars are stamped at their end); law.py seals research only from June 2026, so it does not protect a narrower window.
   Edge events whose support is outside the window keep their row with a support-unavailable status. Evidence: a NoRead stub proves
   no file outside the window is opened. (D: 25Oct R14; T: kit 14)

## Applying it by tool type
Every item applies to every tool unless NOT_APPLICABLE is justified. The usual justified exceptions:
- Producers and readers: D3 (idea diversity) may be NOT_APPLICABLE; C, D1-D2, E and H always apply. Add producer-design's metric
  delivery contract.
- Detectors, grading, context, profile, cause and situations: all items apply, and D1 means the full Sep 2025-Feb 2026 population
  (first a 3-coin set, then the whole historical roster).
- Live tools: add the live install items of research-tool-design section 11.

## Lessons this checklist carries (25 Oct 2026)
- "Closed for scope" on 5 small cases left C3, C4, D1, E2 and F2 NOT_PROVEN on grading, Context, Profile and Cause. A review must list
  them as NOT_PROVEN, not accept the scope wording.
- Generic input (C1) is not proven until the bigger input's real contents are met (C3, C4): same code, different data.
- 25 Oct afternoon (Context, Profile, Cause, Situations, Decisions, Outcomes, Exits): every tool passed its independent arithmetic
  oracle and still failed review on admission (B4, G5, K6), run integrity (K4, K5, L2), event identity (B5), clocks of missing values
  (H3, H4), refused values published as numbers (G6), masking (G7) or cache identity (F4). Arithmetic agreement is never the whole review.
- Builder checklists said PASS or NOT_APPLICABLE where testers proved FAIL (Situations F3 and M1; Decisions K2 and C5). Re-derive
  every item from evidence; a builder's verdict is input, not output.
