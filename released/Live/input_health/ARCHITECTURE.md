# ARCHITECTURE: input_health LIVE_INPUT_HEALTH_V0_2 (LIVE4, 2026-11-05, made true for V0_2 on 2026-11-06 by T2A; status: release candidate)
V0_2 note (T2A, 6 Nov): this page was written for V0.1 with V0.2 plans. Where a part is not built it now says `not included`; the code is byte-equal to review package V0.2 (contract.py cd256a84b5c9a539, health_core.py 2e15880eec72db3f).
Made from ${HOME_DIR}/volat_release/Templates/ARCHITECTURE_TEMPLATE_V1.md (sha16 87a291abad6aca53), H24. Detail and reasons: plan team/RESEARCH/plans/PLAN_INPUT_HEALTH_20261105.md V2 (sha16 f23428e0b982b695, below "the plan"). Reviews of the plan: GPT REVIEW.md 05875c8073ae5efc (HOLD), STRATEGY ANSWER.md f73bd2e18e40ffcf.

## 1. Identity
| field | value |
|---|---|
| tool | input_health (volat_release/Live/input_health) |
| version | LIVE_INPUT_HEALTH_V0_2 (CHANGELOG.md) |
| area | Live |
| owner seat | LIVE4 |
| reviewers | GPT (fresh session, REVIEW.md above: HOLD on the plan) and STRATEGY (LIV-ASK1, LIV-ASK2 PASS WITH ITEMS, LIV-ASK3 REVIEW_V1 eaeec7155cbd58a4 HOLD; LIV-ASK4 package V0.2 owed): state in team/LIVE4/loop/LIVE_CHANGE/trials/T2A_INPUT_HEALTH_RELEASE/REVIEW_STATE.md |
| status | release candidate: staged RELEASE_LIVE_INPUT_HEALTH_V0_2.json in team/LIVE4/wip/RELEASE_INPUT_HEALTH_V0_2 (not installed) |
| asked by | the owner: every strategy behaves the same under outages. Each strategy names how many minutes it may run without an input, and it is not valid again until that input is refilled |
| related | read by: the engine (first user, team/LIVE4/wip/ENGINE_20261104/fd_engine.py); later every strategy. Reads: what the caller hands it (arrivals); optionally feed health HEALTH_NOW.json (Live/feed) |

## 2. Purpose and scope
### 2.1 The question it answers
At this second, is each input of a strategy usable (FRESH, CARRIED, STALE, RECOVERING, UNKNOWN), and may the strategy act now in each phase (open, fill, exit), with the reason written down, by one shared rule set declared per input.
### 2.2 What it does NOT do
| expected | done instead by |
|---|---|
| record or refill raw data | Live/feed (recorder), Live/feed_refill (next-day refill) |
| judge the raw recorder streams | Live/feed health (hc_l3_table.py STREAMS, HEALTH_NOW.json) |
| compute metrics (SLOW_LEVEL, MARKET_READING ...) | live_inputs (main, coin, ctxm, alarms) |
| decide trades | each strategy engine (fd_engine.py); input_health only answers "may I" and logs why |
| choose the limits | STRATEGY per strategy, with the owner's word; the outage test measures them (plan V2.5) |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| a strategy engine (the engine now) | imports code/health_core.py; calls observe() on every arrival and verdict() before every action | the verdict and reason |
| the owner, STRATEGY, LAB4 | the caller's log (the engine: HEALTH, VERDICT, SKIPCOUNTS lines); `check-log` not included in V0_2 | HEALTH log, SKIP counters |
| an agent adding a strategy | adds strategies/<NAME>.json and contract rows | TOOL_CARD.md |
### 2.4 Done means
For the first strategy: every planted case of section 12 gives the frozen expected state and verdict (0 differences); every mutant of 12.3 is caught; the replay of a live day (as-known arrivals) gives the same verdict log twice (byte-identical) and equal to live; each verdict call under 50 us median, main tick still under 1 s; memory added under 50 MB.

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | load the contract and a strategy card; refuse unknown codes, duplicate rows, non-finite or negative limits, unknown columns, before anything runs | t_contract_refusals |
| F2 | give each (input, scope) a state at any `now` from its arrivals: UNKNOWN before the first usable value; FRESH while age <= max_stale_s; CARRIED while max_stale_s < age <= carry_max_s (carry allowed); STALE after; RECOVERING after STALE until the recover rule holds | t_states_edges |
| F3 | age from avail_ts (when the caller could first read it) for the event_ts asked; a carried value keeps its original age (never refreshes itself) | t_carry_keeps_age |
| F4 | recover rule `fresh_samples:n` (n consecutive fresh arrivals, each within cadence+grace of the last) | t_recover_n |
| F5 | event-driven inputs (alarms) judged by their heartbeat, never by silence; no heartbeat within its limit = STALE | t_heartbeat |
| F6 | strategy verdict per phase (open, fill, exit): INVALID if a required input is UNKNOWN/STALE/RECOVERING; DEGRADED if one is CARRIED and the card allows carry for that input in that phase; else VALID; with the list of reasons | t_verdict_phases |
| F7 | write one HEALTH line per state change and one VERDICT line per call that refuses or degrades (code, scope, state, age, reason); never a silent refusal | t_log_on_change |
| F8 | per-input SKIP counter per day | t_counters |
| F9 | duplicates (code, scope, event_ts) ignored (V0_2 has no revision_id: a revised value with the same event_ts is ignored too); an older event_ts arriving later never makes the input fresher | t_dupes_late |
| F10 | the health itself expires: a verdict asked with no observe() for longer than health_max_silence_s answers INVALID HEALTH_SILENT | t_health_silent |
| F11 | a restart starts every input at UNKNOWN (no state carried across a restart in V0.1 and V0_2) | t_restart_unknown |
| F12 | holes(code, scope, now): the intervals with no fresh value (last avail + max_stale to the next avail), from arrivals only, known by now | t_holes |
| F13 | first_seen(code, scope, now): the first usable avail since start (what live knows begins there; STRATEGY Q2) | t_first_seen |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | verdict() median under 50 us, p99 under 500 us, for 1 strategy with 10 inputs x 52 coins | bench test in units |
| N2 | memory | under 50 MB for 52 coins x 10 inputs | units (tracemalloc off; resource maxrss) |
| N3 | disk | HEALTH log under 20 MB a day | 24 h shadow |
| N4 | cores | none of its own: runs inside the caller's process | design |
| N5 | same output | same arrivals and `now` sequence = byte-identical logs | t_determinism |
| N6 | availability | no thread, no timer of its own; caller's tick drives it | design |
### 3.3 Constraints
Mac mini; runs inside the strategy service (the engine); Python 3.11 of the live env; numpy not required (pure Python core); no new package; main tick under 1 s; memory under 11 GB total (the owner 3 Nov 15:57Z, JOURNAL_LIVE4_V72.md).
### 3.4 Owner laws that apply
- 5 Nov 07:31 Berlin: never lose information, refill, everything live, no restarts unless a new version (STATE goal a41fd440).
- 5 Nov ~12:00 Berlin: per-input limits and recovery, the same for every strategy (section 1).
- Keep what live knew (DECISIONS.tsv LIVE4).
- GAP/LATE exits, and cancel after a max fill delay: agreed (DECISIONS.tsv LIVE4).
- 5 Nov 12:39:09Z: November live days may be used, also for scoring (DECISIONS.tsv LIVE4; to be confirmed by STRATEGY for scoring).
- Paper only, no keys; services only by the owner's paste; small unit tests first; nothing deleted (twins).

## 4. Context
```
 recorder -> live_inputs (main, coin, ctxm and alarm exports) -> strategy source (fd_live_source.py) --arrivals--> [ input_health ] --verdict--> strategy engine (fd_engine.py)
                                                                                                  |--> HEALTH / VERDICT log --> daily report, checker
```
| neighbour | direction | what passes | contract | owner |
|---|---|---|---|---|
| strategy source adapter | in | observe(code, scope, event_ts, avail_ts) (V0_2: no ok, revision_id or value_present argument; a duplicate or older event_ts is ignored) | code/health_core.py docstring | strategy owner (LIVE4 for the engine) |
| strategy engine | out | StrategyHealth(contract, card).verdict(phase, now, coin=None) -> Verdict(word, reasons); holes(), first_seen(), state() | same | LIVE4 |
| contract and card files | in | contracts/INPUT_CONTRACT_V1.tsv, strategies/<NAME>.json | DATA_DICTIONARY.tsv | LIVE4 rows, STRATEGY values |
| feed health | not included in V0_2 (planned) | HEALTH_NOW.json as one more input | Live/feed DATA_DICTIONARY | LIVE4 |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | checked how | if missing |
|---|---|---|---|---|---|
| input contract | contract | contracts/INPUT_CONTRACT_V1.tsv (in the home) | tsv, header fixed | F1 loader | refuse 2 |
| strategy card | card | strategies/<NAME>.json | json | F1 loader | refuse 2 |
| arrivals | none (in memory, from the caller) | n/a | function calls | type and finiteness check per call | ValueError, logged |
### 5.2 Outputs
| output | where | format | fields | who reads |
|---|---|---|---|---|
| HEALTH lines | StrategyHealth.log_lines (in memory); the caller writes them into its own log (the engine: its log_*.tsv) | tab-separated text, one line per change | DATA_DICTIONARY.tsv | daily report, checker |
| VERDICT lines | same list | tab-separated text, one line per DEGRADED or INVALID verdict | DATA_DICTIONARY.tsv | checker |
### 5.3 Time
All times are UTC seconds as floats or ints given by the caller: event_ts (what the value describes), avail_ts (when the caller could first read it), now (the engine's clock, fd_engine owns now). input_health never reads the wall clock: replay and live give the same answers for the same calls (N5). A value whose avail_ts is after `now` is not usable at `now` (no lookahead), test t_no_lookahead.
### 5.4 Empty values and refusals
| case | word | never |
|---|---|---|
| no value yet | UNKNOWN | treated as fresh |
| value present but too old | STALE (age) | silently used |
| carried | CARRIED (original age) | counted as fresh |
| event input with no heartbeat | STALE NO_HEARTBEAT | read as a quiet market |
| health not fed | INVALID HEALTH_SILENT | VALID |

## 6. Design
### 6.1 Layers
| layer | holds | contract |
|---|---|---|
| L1 settings | settings/SETTINGS_EXAMPLE.env lists the keys a caller sets (contract, cards, log_dir, health_max_silence_s); no loader in V0_2 (the caller reads its own settings: the engine input_health_home, health_max_silence_s) | only place a path lives |
| L2 contract | code/contract.py: load and check contract and cards | read only; refuses before use |
| L3 core | code/health_core.py: InputTrack (per input and scope), StrategyHealth (verdicts) | pure: no I/O, no clock |
| L4 log | not included in V0_2: health_core keeps the lines in log_lines and the caller writes them | one line per change |
| L5 entry | input_health.sh: check, units, version | refuses before output |
### 6.2 Components
```
contract.py --(Contract, Card)--> health_core.StrategyHealth --(log_lines)--> the caller's log
                                     ^ observe()        | verdict()
                           strategy source          strategy engine
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs |
|---|---|---|---|
| age | health_core.InputTrack.state (second value) | s | now, avail_ts of the newest arrival known at now |
| input state | health_core.InputTrack.state | word | age, contract row, recover progress |
| strategy verdict | health_core.StrategyHealth.verdict | word + reasons | input states, card |
| skip count | health_core.StrategyHealth.counts | count/day | refused verdicts |
### 6.4 Processes, threads and limits
None of its own: called inside the strategy process, on its thread. No timer: the caller's tick calls verdict() (F10 protects against a caller that stops feeding it).
### 6.5 Errors, refusals and exit codes
| situation | does | code |
|---|---|---|
| bad contract or card | refuses at load, names row and column | ContractError; entry exit 2 |
| bad observe() call (non-finite time, unknown code) | ValueError naming it; the engine logs and treats the input as UNKNOWN | n/a |
| tests fail | entry `units` exit 3 | 3 |
### 6.6 Speed and memory design
One InputTrack per (code, scope): last usable (event_ts, avail_ts), state, fresh-run counter, the applied arrivals of the last keep_s = max(7200, 2 x carry_max_s, 2 x max_stale_s) seconds (so a state at an earlier second uses only what was known then, ASK3 M1; bisect, O(log n)) and the holes. Dict of tracks keyed by (code, scope).
### 6.7 Same output every time
No wall clock, no random, no set order in output; log lines in call order; floats written with fixed format (%.6f).
### 6.8 Extension
New input = one contract row. New strategy = one card json listing inputs per phase. New recover rule kind = one function in health_core.RECOVER registered by name, with its test. No strategy code inside input_health.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | writes | exit |
|---|---|---|---|
| check | loads the contract and every card; path scan of code/ | nothing | 0 / 2 / 3 |
| units | every test in tests/ | nothing in the home | 0 / 3 |
| version | prints the edition | nothing | 0 |
| check-log | not included in V0_2 (planned: admissibility checker on a day's logs) | - | - |
### 7.2 Files and APIs other tools read
Python API (health_core.StrategyHealth.observe/verdict, docstrings), HEALTH/VERDICT tsv (DATA_DICTIONARY.tsv). A breaking change = new major version and a board line.
### 7.3 TOOL.json
TOOL.json V0_2, written by hand from input_health.sh and the code; tests/test_register_v1.py checks its edition.

## 8. Implementation
### 8.1 Language, runtime and packages
Python 3.11 (the live env of the engine); standard library only.
### 8.2 Code rules
No machine path in code; -B; small functions; docstrings with inputs, outputs, refusals; no print in the core.
### 8.3 Shared code and copies
None: no copied code. The home kit (H17) is not vendored in V0_2 (no bin/home_v1.py); the release is staged by hand as LIVE_ENGINE_V0_4_1 was.

## 9. Where everything is placed
### 9.1 The home (dev tree: team/LIVE4/homes/input_health)
```
input_health/  input_health.sh  ARCHITECTURE.md README.md TOOL_CARD.md TOOL.json DATA_DICTIONARY.tsv REGISTER.tsv CHANGELOG.md
  code/ contract.py health_core.py
  contracts/INPUT_CONTRACT_V1.tsv   strategies/EXAMPLE.json   settings/SETTINGS_EXAMPLE.env
  tests/ test_health_core.py (contract and core, planted, seconds) test_register_v1.py mutants.py
```
### 9.2 Outside the home
| what | where |
|---|---|
| test output | ${DATA_DRIVE}/judge_scratch/input_health/<run> |
| live logs | the strategy's log folder (the engine: ~/volat_store/livelayer_shadow/<strategy>/day=D/) |
| runner jobs | orch1_20260817/runner/Q_V18 (id from tools/job_alloc.py) |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| contract | contract tsv, relative to the home | contracts/INPUT_CONTRACT_V1.tsv | yes |
| cards | folder of strategy cards | strategies | yes |
| log_dir | where HEALTH/VERDICT logs go | (caller gives) | yes for live |
| health_max_silence_s | F10 limit | 10 | yes |
Unknown keys refused.

## 11. Running it on the Mac
### 11.1 Runner job
Tests run as a Q_V18 job: `bash input_health.sh units`, WRITES_MB 1, MEM_MB 100, 1 core, declared 2 minutes.
### 11.2 Live services
None of its own. It runs inside com.volat.engine after a the first strategy release that imports it (the owner's paste).

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks |
|---|---|---|---|
| L2 | tests/test_health_core.py class Contract | bad rows: unknown code, duplicate, NaN, negative, unknown column | refusals |
| L3 | tests/test_health_core.py | arrival sequences for a 3 s input, a 1 min input with carry (SLOW_LEVEL), an event input with heartbeat | F2-F11 at edges limit-1, limit, limit+1; n-1/n |
### 12.2 Proof of meaning
Expected states are written by hand in the test tables before the code runs (independent of the code). Not included in V0_2: independent outage timelines by LAB4 or GPT (plan V2.5; GPT REVIEW M5).
### 12.3 Guards
| guard | how |
|---|---|
| no lookahead | t_no_lookahead: avail_ts > now never usable |
| no silent refusal | t_log_on_change + mutant |
| mutants | tests/mutants.py: 10 mutants (CARRIED as FRESH, carry refreshes age, no recovery after a hole, VALID when health silent, off-by-one, state from a later arrival, look-ahead, older event fresher, hole not recorded, silent refusal); each must fail a test; copies made with copyfile so they run from a read-only install |
| same output | t_determinism: two runs, identical logs |
| paths | path scan (no /Users, /Volumes in code/) |
### 12.4 Change and refactor gate
the first strategy release with input_health: replay of a recorded day with no hole gives decisions identical to the current service (plan E2).
### 12.5 Performance
bench in units (N1, N2); then in the the engine replay job: tick time and memory before/after.

## 13. Release and install
V0_2: a staging folder with RELEASE_LIVE_INPUT_HEALTH_V0_2.json (sha16 of every file), then one runner job: HELD install to volat_release/Live/input_health/LIVE_INPUT_HEALTH_V0_2, read-only, sha16 check, units from the install with the dev tree and GitHub unreadable (T2A JOB_A_DRAFT.sh). It has no service of its own; a caller uses it by naming the exact edition folder. Two reviews on the staged sha16s first (PROTOCOL_LIVE_V1 section 3).

## 14. Operations
### 14.1 Watching it
Daily: SKIP counters per input and the HEALTH log size; any INVALID minutes listed in the the first strategy daily report.
### 14.2 Failure modes
| failure | seen | happens | do |
|---|---|---|---|
| contract wrong | check exit 2 | service not started | fix the row |
| caller stops feeding | HEALTH_SILENT verdicts | no new trades | look at the source adapter |
| limit too strict | many INVALID minutes | trades missed | STRATEGY reviews the limit with the outage test |
### 14.3 Runbook
`bash input_health.sh check`; `bash input_health.sh units` (as a runner job).

## 15. Safety
Nothing deleted; no secrets; never writes into volat_release or GitHub except by the release steps; only blocks actions, never places them.

## 16. Documents of the tool
V0_2: README.md, TOOL_CARD.md, TOOL.json, DATA_DICTIONARY.tsv, REGISTER.tsv, ARCHITECTURE.md, CHANGELOG.md. Not included: SCOPE.md (scope is section 2 here), REQUIREMENTS (section 3), TOOL_CHECKLIST.

## 17. Decisions
| id | decision | options | why | owner ruling |
|---|---|---|---|---|
| D1 | own Live tool, not inside the engine | inside the engine / own tool | every strategy reuses it (the owner ~12:00 Berlin) | plan 8b; GPT section 5 agrees |
| D2 | pure core, no clock, called by the engine | own thread / pure | same answers live and replay (N5); fd_engine owns now | design |
| D3 | after refill keep what live knew | rebuild / keep | replay equals live | the owner 12:35:07Z |
| D4 | GAP/LATE exits, cancel unfilled after max_fill_delay | as is / rules | stale-price exits today (fd_engine.py:303-305) | the owner 12:36:18Z |
| D5 | limits marked by source: RULING / CODE_NEED / UNMEASURED | guess / mark | no study measured them (STRATEGY ANSWER sec 1) | STRATEGY |

## 18. Words used
| word | means |
|---|---|
| arrival | one call observe(): a value for (code, scope, event_ts) that the caller could read at avail_ts |
| age | now - avail_ts of the newest usable value |
| FRESH / CARRIED / STALE / RECOVERING / UNKNOWN | input states of F2 |
| VALID / DEGRADED / INVALID | strategy verdict per phase (F6) |
| phase | open (new entry), fill, exit |

## 18b. The the first strategy contract rows (contracts/INPUT_CONTRACT_V1.tsv, V0.1 after the 13:0xZ wiring)
| code | scope | arrivals | max_stale_s | carry_max_s | source |
|---|---|---|---|---|---|
| ALARMS | market | export_alarms TICKS minute rows (minute m, written about m+7 s): the detector's heartbeat (answers STRATEGY Q4) | 71 | 0 | CODE_NEED (60 s + 11 s) |
| PX3S | market | the trade stream watermark that finalizes 3 s bins (ll_px3s_live_v1); market-wide so a quiet coin is no hole | 6 | 0 | CODE_NEED (card K:19) |
| SLOW_LEVEL | market | the slow level rows of the ctxm export as read | 120 | 3600 | RULING (d); 120 UNMEASURED |

## 18c. GPT REVIEW M1-M7 closure (V0.3, 6 Nov 2026)
| id | must-fix | answer in V0.3 | test |
|---|---|---|---|
| M1 | which equality | Three kinds, and only these are claimed: E1 the same arrivals give the same states, verdicts and lines (replay = live); E2 an answer at a second is never changed by a later arrival (a refill or a backfill does not rewrite what live knew; log lines are append-only); E3 the outage behaviour is the one fixed per phase by the card (section 6). NOT claimed: a run with a hole equals a clean run, before or after a refill (a missed admission changes occupancy and later state). The strategy layer's kill rule compares only E1/E2 (replay byte-identity), never a holed run with a clean one | M1_Equality (3) |
| M2 | open trades and pending entries | input_health answers per phase: exit and fill are INVALID inside a hole and until recover_n fresh samples after it; the hole is known only at its end (holes()), so a GAP or LATE exit is booked with known_at = the recovery second (the engine's rule, fd_engine STRATEGY ASK3 M2 and S3 of the strategy layer) | M2_OpenTrades (4): the hand timeline T30 |
| M3 | clocks | every arrival has event_ts, avail_ts, rev; revisions are known only from their arrival (known_rev); a duplicate or older event never refreshes the age; a future-dated sample is refused and logged; same-second arrivals keep arrival order; a restart knows nothing (UNKNOWN) | M3_Clocks (5) |
| M4 | lifecycle and dependencies | contract V2 upstream: a derived input is never fresher than its inputs (reason D:STALE(Q)); event inputs are judged by their heartbeat (detector progress: ALARMS = TICKS rows); snapshot() expires for other readers (snapshot_usable); restart = UNKNOWN and recover_n again; bad lineage refused at load | M4_Lifecycle (5) |
| M5 | proof not vacuous, not common-mode | expected states typed by hand (T30); tests/oracle_check.py recomputes every verdict from the raw arrivals with no kept state and checks an action record: NO_ROW, MISSING_VERDICT, WORD_DIFFERS, ACTED_ON_INVALID, NOT_TAKEN (inert), NO_OPPORTUNITY (vacuous); each corruption is planted and must be rejected; 15 mutants of the core | M5_Proof (4), mutants.py |
| M6 | data window | input_health reads no data: no file (except the contract and card paths given), no clock, no network; the core imports only bisect, math, time (strftime of the count day), collections. The research window is the reader's duty: the strategy layer's S0 refuses a replay day outside the GATES window before any open | M6_DataLaw (2) |
| M7 | inventory | every input the the first strategy engine reads is a contract row (8); the five entry readings are observed (logged, never gating) until STRATEGY rules their limits (UNMEASURED); load_card(declared=) refuses an engine input the card does not name; overrides stay refused (no looser card limit) | M7_Inventory (5) |

## 19. Risks, open questions
| item | kind | when | who |
|---|---|---|---|
| limits UNMEASURED except SLOW_LEVEL 3600 s and code needs | question | outage test (plan V2.5) | STRATEGY |
| window-coverage recover rule (rule c) lives in ctxm's SLOW_LEVEL, not here | question | GPT re-review | LIVE4 |
| detector heartbeat does not exist yet (STRATEGY Q4) | risk | before the first strategy release | LIVE4 |
| November data for scoring ("I guess") | question | STRATEGY confirms | STRATEGY, the owner |

## 20. Release checklist
- [ ] every section filled; facts sourced
- [ ] F1-F11, N1-N5 tests passed (job numbers)
- [ ] mutants all caught
- [ ] outage timelines (independent) equal
- [ ] the engine replay equal; tick and memory measured
- [ ] docs of section 16 complete; blind agent card test
- [ ] 2 reviews answered
- [ ] RELEASE json; install; tests from the install
