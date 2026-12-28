# ARCHITECTURE: echo_share V0.1 (BUILDER7, 8 Dec 2026; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | echo_share (testlab/tools/echo_share), V0.1, test lab, owner seat BUILDER7, status DRAFT |
| reviewers | tester T1-T3, judge J1 (testlab/keeper/flow_one.toml) |
| asked by | the owner's analysis shelf, job J9 (ASK.md); input redefined by lab owner ruling 1 (testlab/rulings/echo_share_1.md, 8 Dec 2026) |
| related | reads cut files made by testlab/keeper/make_real_cut.py; runs testlab/tools/receipt as its own command |

## 2. Purpose and scope
2.1 Question: how much of an event stream is echoes of itself, and does one stream excite another (ASK.md line 1).
2.2 Not done: re-implement any tick fit; read a store or run guard_v9g (the cut maker does, ruling points 1-2); choose coins, streams or decay; a return after costs (ruling point 5, not needed); a text document as output.
2.3 Users: the analysis shelf and any lab member run the one command on cut files and read streams.parquet and pairs.parquet; the tester's tests.
2.4 Done: the tester's tests pass in testlab/.venv_analysis, test_real_* included on testlab/real_cases/cuts (ruling point 4).

## 3. Requirements
| id | the tool must |
|---|---|
| F1 | refuse, before any fit, a cut holding a minute_t at or after 1780272000, naming that minute, exit non-zero (ruling point 2, R12) |
| F2 | read only coin, minute_t (int64 seconds) and the columns the --stream rules name; refuse a missing column or a minute_t not int64 |
| F3 | build one stream per --stream rule x coin, named coin:NAME, events = minute_t where the strict rule holds, empty values never holding it (ruling point 6) |
| F4 | fit all streams in one tick.hawkes.HawkesExpKern with the caller's --decay |
| F5 | write streams.parquet: stream, coin, rule, n_events, baseline, branching_ratio (answers.toml) |
| F6 | write pairs.parquet: source_stream, target_stream, cross_excitation; one stream gives an empty file with these columns |
| F7 | on any refusal write no streams or pairs file, only the receipt FAIL, exit non-zero |
| F8 | never change a cut; never overwrite an output; one receipt through the receipt tool run as its own command |
Non-functional: seconds per run (R11); 1 core; same rows in the same order on a re-run; memory: the named columns only. Availability N/A (not a service).
Constraints: testlab/.venv_analysis; imports set at B4: tick, numpy, pyarrow, subprocess, json.
Owner laws: RULES.md R1-R7, R9, R11-R14; lessons CL01-CL05, TL01, L-007-L-009, L-012 (B2).

## 4. Context
cut files (make_real_cut.py through guard_v9g) -> [echo_share] -> OUT_DIR/streams.parquet, pairs.parquet, receipt -> analysis shelf, tester. Contracts: answers.toml (B5); receipt DRAFT_SCHEMA in testlab/tools/receipt/src/receipt.py.

## 5. Data
5.1 Inputs (arguments, never copied): --cut CUT.parquet (one or more, one coin-day each); --stream NAME=COLUMN>VALUE or NAME=COLUMN<VALUE (one or more); --decay (1 per second); --out OUT_DIR. Cut columns read: coin (text), minute_t (int64 unix seconds, minute end), the named float64 columns (ruling point 1).
5.2 Outputs: streams.parquet key stream; pairs.parquet keys source_stream, target_stream; receipt (answers.toml).
5.3 Time: minute_t only, int64 unix seconds, minute end (ruling point 3); t is not read. Event times to tick = minute_t minus the earliest minute_t of all cuts, float64 seconds; end_time = latest minute_t minus that earliest one. Nothing at or after 1780272000.
5.4 Empty and refused: an empty (null or NaN) value never holds a rule; a stream with no event is refused; a refusal writes the error on stderr and the receipt FAIL only.

## 6. Design
6.1 Layers: L1 settings N/A (all arguments, R7, R13); L2 readers parse_stream (the rule text), read_cut (pyarrow, named columns only, the second lock); L3 compute build_streams (numpy arrays of event seconds), fit (tick HawkesExpKern, baseline and adjacency as tick gives them); L4 writers write_parquet (never overwrite), write_receipt (subprocess); L5 main.
6.2 Flow: parse rules -> read each cut, refuse any minute_t at or after 1780272000 -> join cuts by coin on minute_t -> build streams -> fit -> streams and pairs rows -> write -> receipt.
6.3 Quantity register:
| quantity | defined in | source |
|---|---|---|
| stream | build_streams | decisions.toml what a stream is |
| baseline | fit (tick baseline) | decisions.toml branching ratio and cross-excitation |
| branching_ratio | fit (tick adjacency diagonal) | decisions.toml branching ratio and cross-excitation |
| cross_excitation | fit (tick adjacency, target row, source column) | decisions.toml branching ratio and cross-excitation |
6.4 One process; a child for the receipt tool through subprocess; no threads.
6.5 Exit codes: 2 bad or missing argument, file or column, bad rule, duplicate stream name; 3 minute_t at or after 1780272000, stream with no event, tick refusal, output exists or receipt tool fails; 0 written, paths on stdout.
6.6 Only the named columns are read; one fit per run.
6.7 streams sorted by stream; pairs by source_stream, target_stream; fixed columns and types; no wall clock in the parquet files.
6.8 Extension N/A: one job, the ask's two tables.

## 7. Interfaces
The card's one command, word for word (answers.toml command):

testlab/.venv_analysis/bin/python -B testlab/tools/echo_share/src/echo_share.py --cut CUT.parquet [--cut CUT2.parquet ...] --stream NAME=COLUMN>VALUE [--stream NAME=COLUMN<VALUE ...] --decay D --out OUT_DIR (ruling: testlab/rulings/echo_share_1.md points 1, 2 and 6: the tool reads the cut files the caller names, one parquet per coin-day, a stream is named NAME=COLUMN>VALUE or NAME=COLUMN<VALUE, several --stream give several streams, no --guard argument. ask: runs in the analysis env testlab/.venv_analysis, fits Hawkes processes with tick. --decay is the exponential kernel decay the caller gives, in 1 per second, passed as is to tick.hawkes.HawkesExpKern, decisions.toml)

TOOL.json N/A: the lab card holds the command.

## 8. Implementation
Python in testlab/.venv_analysis; tick (HawkesExpKern), numpy, pyarrow (B4). R13: with for every open, no bare except, no machine path, receipt tool found by searching folders above the code and the working folder, -B, ruff and pyright clean. Shared code N/A (shared base empty, B3).

## 9. Where everything is placed
Home testlab/tools/echo_share: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/echo_share.py, tests/. Outside: cuts and OUT_DIR from arguments; no caches.

## 10. Settings
N/A: all arguments (R7, R13).

## 11. Running it on the Mac
N/A: run directly in the lab, seconds.

## 12. Tests
The tester's tests. Proof of meaning (B3 proof row): tick SimuHawkesExpKernels streams with known baseline and adjacency fitted back near the truth; a Poisson stream near zero branching. Real: test_real_* on CUT_SOL_20251014 (real_sample) and the BTC, ETH, HYPE cuts (ruling point 4). Second lock: a cut with a minute_t at or after 1780272000 refused. Mutants at T3. Change gate N/A (first edition).

## 13. Release and install
N/A: test lab tool; B8 registers it.

## 14. Operations
Watch the exit code and the receipt. Runbook: the section 7 command on cut files, once the tests pass.

## 15. Safety
Cuts read only; never overwrites; writes only in OUT_DIR; refuses before fitting on any minute at or after 1 Jun 2026.

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions (each in decisions.toml)
| id | decision | source |
|---|---|---|
| D1 | input = cut files, no store read, no guard run | ruling 1 points 1-2 |
| D2 | second lock: minute_t at or after 1780272000 refused, naming the minute | ruling 1 point 2 |
| D3 | clock = minute_t int64 seconds | ruling 1 point 3 |
| D4 | real sample CUT_SOL_20251014 (+ BTC, ETH, HYPE cuts) | ruling 1 point 4 |
| D5 | no return after costs | ruling 1 point 5 |
| D6 | a stream = one NAME=COLUMN>VALUE or NAME=COLUMN<VALUE rule x one coin, named coin:NAME | ruling 1 point 6 |
| D7 | decay = the caller's --decay, no default | |
| D8 | branching ratio = adjacency diagonal, cross-excitation = off-diagonal, as tick gives them | |
| D9 | receipt counts and result | |

## 18. Words used
stream: the minute_t of one coin's minutes where one --stream rule holds. baseline: tick's baseline rate, events per second. branching ratio: the expected number of a stream's events triggered by one of its own events. cross-excitation: the expected number of target events triggered by one source event. cut: one parquet per coin-day made by make_real_cut.py.

## 19. Risks, open questions, what to revisit
| item | kind | who |
|---|---|---|
| cuts of different days give one time line with gaps between days; the fit counts the gap as minutes with no event | question | judge or lab owner |
| only CUT_SOL_20251014 is set as real_sample (the hook refused a ';' list); the other three cuts are named in decisions.toml | risk | tester, keeper |
| the stamped claims C1, C3, C6 still name the old input (boolean --events, --time, guard_v9g) | question | tester, judge |
| receipt pass_line text and its source | question | judge at B7 |

## 20. Release checklist
N/A: not released; the keeper's steps stand in for it.
