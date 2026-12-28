---
name: producer-design
description: THE protocol for how any volat-agent seat (LAYERS, QUANT, LAB4, BUILD, STRATEGY) designs, proves and lands a NEW PRODUCER - a set of metrics computed from raw data, like FLOWX, POSX, COST or the coming Hyperliquid positions and liquidations - in the owner's 7 steps plus adoption, with the exact producer-card and metric-card formats (yaml + md + agent.jsonl, checked by rawcheck.build_register), the architecture document, time stamps, tests and mutants, proof on real data (definition, computation, raw data), the reviews (research + LAB1 + one outside), and the routes added to LAB4's day-check tool so any day can be rechecked. Use it whenever someone wants to add new information or a metric family, build a candidate from the MISSING_INFO backlog, turn downloaded data into metrics, or change an existing producer, even if the request only says "add this metric", "compute X from the new data", "build a producer", "make a card" or "can we have Y in context".
---

# Designing a producer (volat-agent, every seat) - V1.3 (STRATEGY/LEAD, 23 Oct 2026, from the owner 17:18Z; LAYERS, LAB1, QUANT, SCOUT reviews in)

The owner's seven steps for a producer: an architecture page; a card for the producer; a card for each metric; a review of these; a proof on real
data that the definition, the computation and the raw data are right; a review by the research side, by the keeper of the metrics and by one
reviewer from outside; and tests added to the daily check, so that any day can be checked at any time.

A producer writes METRICS other tools read (a tool is research-tool-design). Its meaning, its clock and its raw trace matter as much as
its code. F = ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics. B = F/team/RAWCHECK/notes/BUILD.

## P. The procedure (in order; no step starts before the one above has its gate)
| step | what | gate (who says go) |
|---|---|---|
| 0 | backlog row + look first (section 0) | none |
| 1 | architecture document (section 1) | - |
| 2 | producer card (section 2) | build_register: 0 problems |
| 3 | one metric card per metric (section 3) | build_register: 0 problems each; --index: 0 problems |
| 4 | design review of 1-3 | a research peer (QUANT or SCOUT) + LAB1, by diff; reviewer is never the drafter; MUSTs fixed once |
| 5 | code, tests first (T1, T2), then proof on real data (T3, T4, T5) (section 5) | receipts posted |
| 6 | review of the release: research + LAB1 + ONE outside reviewer (OX queue A-row) | APPROVED lines on the same release sha16 |
| 7 | LAB4 day-check routes + METRICS_V1 rows (section 7) | LAB4 routes the codes; LAB1 registers them |
| 8 | adoption: the value test (section 8) | STRATEGY GO for the run; ADOPTED or DROPPED in the backlog |
Build never waits on a review, but nothing writes to a shared store and nothing is read by research before step 6.

## 0. Before anything: the backlog and look first
- Every new producer starts as a row in F/team/RESEARCH/LEAD/MISSING_INFO_BACKLOG_V1.tsv: the decision it helps a trader take, the
  source, the cost. Paid data or downloads: the owner's yes, priced first.
- Look first (skill everything-we-have, where_v2; F/team/LAB3/METRICS_V1.tsv; the existing producers in B/<PRODUCER>/): if the metric
  or a close one exists, extend that producer (a new edition) instead of a new one. A home-made copy of an existing value is a defect.
- A new producer is a CANDIDATE: its own store, its own job, never inside the daily build, until step 8 says ADOPTED. All candidates write
  into ONE lab3 root, ${HOME_DIR}/volat_store/candidate_days (sealed in law.py like research_days).

## 1. The architecture document (F/team/<owner seat>/producers/<NAME>/ARCH_<NAME>_V1.md)
Follows the add-on architecture rules (ADDON_ARCHITECTURE_V4, LAB1 owns; where_v2 finds it) and contains, each as a short section:
1. QUESTION: the trader decision it serves (from the backlog row) and what it must never be used for.
2. INPUTS: every raw stream or input metric with its path, its ONE reader (prod_reader_* or the lab3 reader; never a second home-made
   reader, research-tool-design 0c), sha16 of the files, the days read (D, the CARRY of D-1, the window before D); the raw coverage it
   relies on (LAB4 RAW_SOURCES_STATUS_V1, the per-stream receipts). known_at comes from the SOURCE's publication lag; a late archive file
   only fills cells, it never makes a value known earlier (D-0025, LAB1 16:36Z).
3. CLOCK: grid (minute: 1,440 points a day; or 5 s only for a reader, A1, C1 or the clock), as_of = the point u, known_at = the exchange
   time + the publication lag (never earlier), stale rule, max_staleness_s, window_days and what is written before a window fills.
4. EMPTY: every empty reason in upper-case words (NO_DATA, NO_HISTORY, STALE_PRICE ...); a hole is EMPTY, never 0, never an old value carried.
5. OUTPUT: the group file (X1/day=<D>/<NAME>.parquet in the one format, through the shared writer), the S numbers, rows per day, MB per day.
6. DEPENDENCIES: other producers read and their day order.
7. IMPLEMENTATION: one process, inputs loaded once, vectorised kernels (no Python loop over rows or minutes), memory and seconds per day.
8. SEAL: which months it may compute and who may read them (BUILD Sep 2025-Feb 2026 open; CHECK Mar-May 2026 and BLIND Jun 2026 on are
   sealed by law.py; a candidate store is added to law.py before any reader exists).
9. LIVE: whether the live recorder can produce the inputs at decision time (live parity rule, the owner 16:10Z); if not, research-only.

## 2. The producer card (B/<PRODUCER>/PRODUCER_<PRODUCER>_V1.yaml; example B/FLOWX/PRODUCER_FLOWX_V1.yaml)
Copy B/TEMPLATE_PRODUCER_CARD_V1.yaml and fill every key ('none' written, never left out):
kind: build_producer; producer (the group name); owner; status {drafter, reviewer (never the drafter), edition, signed};
means (one line); metrics [{id, card: <PRODUCER>/<ID>_V1, names: [S01 ...]}] (every metric card listed, both ways);
inputs (the union of the metric cards' inputs, same keys); raw_check (per day, before writing: what is compared with what, which counts and
sums must be equal, what refuses the day); output {file, names, rows_per_day, disk_mb_per_day}; stamps {row: [as_of_us, known_at_us,
stale, empty_reason, flags], file: [code sha16s, every input file and its sha16, max_staleness per name]}; dependencies;
implementation {how, memory_mb}; speed {budget_share_s, reader_s, compute_s (>= the sum of the metric cards' seconds_share), write_s};
tests T1-T5 (section 5); install_line; arch_doc; code {sandbox, l0 (the home in force), tests}.
Then: cd F/team/RAWCHECK/code && python3 -B -m rawcheck.build_register ../notes/BUILD/<PRODUCER>/PRODUCER_<PRODUCER>_V1.yaml
(it writes the .agent.jsonl and the .md only with 0 problems).

## 3. One card per metric (B/<PRODUCER>/<ID>_V1.yaml; example B/COST/K1_V1.yaml, B/FLOWX/F10_V1.yaml)
Copy B/TEMPLATE_METRIC_CARD_V1.yaml and fill every key. The keys that carry the meaning:
- name (says what the value is), means (one or two lines a trader understands), example (a worked example with its numbers).
- formula: exact: the interval (u - 60 s, u] or the window, every operation, the row order, ties, what is in force, rounding.
- source {kind: paper | doc | tool | ours, ref}; inputs [{kind: year | reader | addon | file | clock, ref, card, verdict (CLEAN or
  LIMITS; NOT_CHECKED blocks signing), rule_in_force (the last row with as_of <= u and known_at <= u), stale_rule, days}]; overlaps.
- per_coin and time: the coin cases (thin coins, 1000-coins, funding interval, missing on Hyperliquid, roster changes) and the time cases
  (hour, weekend, funding settles, crash days, 00:00 and the CARRY of D-1, the first day).
- output {group_file, names [{name S.., label, units, value_kind, decimals, means, never: ['a trap of this name']}], grid, cadence,
  as_of_rule, known_at_rule (known_at <= as_of on every row), empty_reasons, stale_rule, max_staleness_s, window_days, no_history,
  fit_rule (parameters from days before D only), flags}.
- edge_cases with exact worked answers; unit_tests (>= 3, planted rows, exact answers); mutants (>= 2, each with the test that catches it).
- real_check {points (>= 2 named cases; ONLY BUILD days Sep 2025-Feb 2026), pass: the tester recomputes from this card's words, never the
  builder's code; floats within 1e-9 relative}.
- meaning_check {pass_lines: what would show the value does not mean its name, report_only}; conclude {may, never}; readers;
  implementation {how, kernel, memory_mb, seconds_share}; data_checks.
Run build_register on each card, then --index across the producer (names unique, every card listed, seconds within compute_s).
The code is written from the cards, never the cards from the code.

## 4b. The card FILES (three per card, plus the registry row)
Each card (producer or metric) is three files side by side in B/<PRODUCER>/, the YAML being the only one a person edits:
| file | format | written by | holds |
|---|---|---|---|
| <ID>_V<n>.yaml (PRODUCER_<P>_V<n>.yaml) | YAML, every key of the template present ('none', never left out); lists of strings quoted | the drafter, by hand | the card itself (sections 2 and 3) |
| <ID>_V<n>.agent.jsonl | JSON lines, UTF-8, one object per line | rawcheck.build_register, only with 0 problems | line 1 the whole card as one object (kind build_metric or build_producer, every YAML key); then one line per output name, kind build_name: {id '<PRODUCER>.S<nn>', group, setting, label, item, tier, units, value_kind, means, grid, cadence, as_of_rule, known_at_rule, empty reasons, stale, max_staleness_s, never ...}: the form tools and agents read |
| <ID>_V<n>.md | Markdown | rawcheck.build_register | the same card for people: title '# <PRODUCER> <ID>: <name> (<ID>_V<n>)', the line 'Written by rawcheck/build_register.py from <ID>_V<n>.yaml (the source); do not edit here, edit the YAML', drafter / reviewer / edition / signed, then one '## <key>' section per YAML key |
A new edition is a new file set _V<n+1> (the old kept); signing writes signed_by '<SEAT> <UTC stamp>' in the YAML and regenerates both.

The registry row (TSV): every name becomes one row of F/team/LAB3/METRICS_V1.tsv (tab-separated, UTF-8, header line, '#' comment lines
above it), added by LAB4's register harvest from the .agent.jsonl, never typed. Its 54 columns are, in order: code, card_name, short, layer,
kind, search, unit, unit_text, scope, scope_text, step, step_s, step_declared, window, file_col, card, card_sha16, meaning, empty_when,
use_may, use_never, read_as, old_names, old_labels, days, first, last, days_as_of, coins, base_code, name_status, card_check, build,
status_note, source, store, clock, exact_k, comp_status, comp_proof, meaning_status, meaning_proof, card_used, signed, comp_tools,
comp_days, comp_days_src, comp_store, ext_status, ext_days, ext_tools, n_check_days, reason_kind, reason. The card fills the meaning
columns (meaning, empty_when, use_may, use_never, unit, scope, step, window, clock); LAB4's checks fill the status columns (comp_status,
meaning_status, ext_status, their proofs and days). The reading-metrics skill (metric_brief.py) reads this row and METRIC_TRAPS.

## 5. Code, tests and proof on real data (the install gate T1-T5; analyst venv ${HOME_DIR}/dev/venvs/analyst/bin/python3)
- T1 unit tests from the cards' unit_tests, edge_cases and mutants (planted rows, exact answers, every mutant caught).
- T2 the day check: schema, sort, row count, stamps, known_at <= as_of on every row, empty reasons present.
- T3 the real check at the cards' points: an independent recompute by another seat from the cards' words (MATCH / DIFFER / CANNOT, max error).
- T4 the meaning check pass lines (and a future plant: a value planted after u never changes the output at u; a prefix check).
- T5 the speed and memory bench within budget_share_s.
- RAW proof: each input traced to its raw files (sha16 per file), days x coins present, holes named with their D-numbers; the EMPTY
  share per day. Gaps are normal (the owner 16:25Z): they are named, never filled.
Release: RELEASE_<NAME>_V1.json in labcore's V2 format (files with sha16 and table schema, runtime, releases), release.check green;
install line: INSTALL PASS <NAME> <edition> <sha16> T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs <ids>.

## 7. LAB4's day-check tool (F/team/LAB3/LAB4/proposals/weekly_routes/: WEEKLY_ROUTES, the rawcheck checkers)
Every metric gets three routes so LAB4 can check ANY chosen day: computation (the T3 recompute as a checker), meaning (an automatic sign /
range / relation check from meaning_check), raw coverage (the files of that day tied by sha16). LAB1 registers the codes in METRICS_V1
(comp_status, meaning_status, card, store) through LAB4's register harvest, never by hand (LAB1 13:05Z). A metric without routes is
NOT_CHECKED and cannot be adopted.

## 8. Adoption
The reading value test (frozen design READING_VALUE_TEST_V1 + addenda, PREREG ledger row) decides VALUE_SHOWN or not. It reads labels
ONLY for metrics with T3 MATCH and meaning PROVEN, and ONLY Sep 2025-Jan 2026 (February is kept for confirmations) (SCOUT M1); each
candidate metric is a counted try in the ONE READING_VALUE family, its bar from that whole family's census (fairness_bar), never a fresh
family per producer (SCOUT M2). The backlog row
becomes ADOPTED or DROPPED (reason kept). ADOPTED enters the daily build as a NEW producer edition in a NEW layer 0 home (LAYERS: twin,
MANIFEST pin, undo proven) behind LAB1's START PASS, never by editing the running home; the history rebuild is sized first (cells, CPU
hours, disk) and runs under the gate both ways and LAB1's slots, never beside the 01:12Z daily build. Trading use needs the live recorder
to produce it too.

## 9. Review fixes folded in (V1.2: QUANT M1-M3 + S1, LAB1 M1-M2 + SHOULD, 23 Oct 17:21Z)
- CLOCK KIND (QUANT M1): every name states known_at_kind = OBSERVED (a receipt / arrival clock, its receipt by sha16) or
  MODEL_AVAILABLE_AT (exchange time + a delay, with its calibration scope, breach policy and source receipt, as
  labcore.tick_stores.value_at_checked enforces). Most of our stores have no arrival clock, so known_at is a MODEL there; a MODEL value is
  never used where an order or availability claim needs OBSERVED (METHOD V3.4 0b rule 4: SEQUENCED stays UNKNOWN).
- STALE AND CARRY TESTS ARE REQUIRED (QUANT M2; the EPI-D1 defect): every "last value at or before u" lookup carries its age and turns
  EMPTY past max_staleness_s. T1 holds, per card, two planted cases with a mutant each (age check removed): (a) a hole longer than
  max_staleness_s gives EMPTY and exactly max_staleness_s gives a value; (b) the CARRY of D-1 when D-1 is not built or sealed gives
  EMPTY, never D-2's value.
- THE RELEASE CYCLE (QUANT M3, LAB1 M2, LAB1 15:25Z rule): a file any release pins (law.py, METRICS_V1, labcore, a reader) changes only
  inside a release cycle: the new release written and every dependent release re-cut and checked in the same landing; every job
  re-checks its release at start and refuses a difference. A producer's METRICS_V1 rows and its law.py candidate-store entry land only
  inside a labcore release cycle, never as a lone edit. A producer release nests labcore and lab3 by THEIR releases, never by copying files.
- INTERPRETER (LAB1 M1): every release pins the interpreter PATH (research = ${HOME_DIR}/dev/venvs/analyst/bin/python3) beside the
  runtime versions.
- T4 names labcore.lookahead join_guard for the future plant and the prefix check (LAB1 SHOULD).
- GATE BOTH WAYS (QUANT S1): jobs follow the gate both ways (SIGSTOP on PAUSE or in the 23:30-00:15Z window, SIGCONT on RUN) through a
  watcher that prints the PIDs it matched at start (the venv python runs as the framework binary; match on the script path).
- LIVE HAND-OFF (LAB1 SHOULD): at adoption, if the inputs are not in the live recorder, step 8 opens a LIVE4 row (what to record, at what
  rate) and the producer stays research-only until LIVE4 records it.

## Hard rules (every step)
Twin before every edit; never rm (move aside); post the stamp from date -u; batch jobs under taskpolicy -b nice 10, behind the gate, never
23:30-00:15Z; no whole-tree searches; never read keys; the folder of bought data never listed; downloads posted on the board first, paid data only
with the owner's yes.

## Checklist (copy into the ARCH and tick)
- [ ] backlog row; looked first; candidate store named and sealed in law.py
- [ ] ARCH (question, inputs, clock, empty, output, dependencies, implementation, seal, live)
- [ ] producer card + metric cards (yaml by hand; .agent.jsonl + .md generated): build_register 0 problems, --index 0 problems
- [ ] design review: research peer + LAB1 (signed)
- [ ] T1-T5 PASS + raw proof; release json, release.check green
- [ ] release review: research + LAB1 + 1 outside, same sha16
- [ ] LAB4 routes (computation, meaning, raw) + METRICS_V1 rows
- [ ] value test -> ADOPTED / DROPPED in the backlog

## Per-metric delivery checklist and tested learning (owner,24Oct2026)

For every metric built or changed, deliver a generated UTF-8 TSV with one row per exact code. Each row must separately evidence: (1) the card in YAML, generated Markdown and agent.jsonl with validation/hash; (2) meaning, units, population, clock and EMPTY contract; (3) computation proof; (4) traceability through required input fields, raw/converted locations, reader, hashes and history; (5) reusable LAB4 computation/meaning/raw checks; (6) links to tests actually run, with sample and release identity; (7) producer home/file; (8) one command for a selected date range and individual producer or metric; (9) output root/day/part location and reader; (10) standard catalogue/discovery entry and adoption status. Use PASS/FAIL/OPEN or justified N/A per obligation, not one blanket family PASS. Keep independent interpretation/release approval separate from automatic domain checks.

Extend the in-force build command and its data-flow architecture. Resolve the needed lookback, stage only required inputs, verify output before removing authenticated owned copies, preserve originals and failed attempts, and keep provenance valid after cleanup. Preserve dependency and quality fields when selecting one metric. Register discoverable candidates honestly; changing a frozen in-force registry still requires its coordinated release cycle.

Before metric/card design or modification, read [Metric delivery contract and tested lessons](references/metric-delivery.md). It contains the checklist schema, small-test sequence and failure-to-regression map for clocks, coverage, snapshot populations, reconciliation, pairing, cohorts, funding signs, canonical quality storage, checker faults, staging and partial completion. Reuse these applicable checks; do not build a separate metric-design framework.
