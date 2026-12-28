# ARCHITECTURE: job_slow_check V0.1 (builder3, 8 Dec 2026; registered at B8 by builder2, 8 Dec 2026; status: REGISTERED)

## 1. Identity
| field | value |
|---|---|
| tool | job_slow_check (testlab/tools/job_slow_check) |
| version | V0.1 (first edition, no CHANGELOG yet) |
| area | TestLab (a check tool for the build, used by baker) |
| owner seat | builder3 (build), the step keeper holds the steps |
| reviewers | the keeper's independent reviewer at each step, the tester at T2 and T3 |
| status | DRAFT |
| asked by | |
| related | reads the build state LOG.txt (build_day_v1) and the runner lanes (orch1_20260817/runner), read by baker P5 and the keeper W4 |

## 2. Purpose and scope
### 2.1 The question it answers
For one build day: how long each step's job took (or has been running) against the same step of the reference day, and which other runner jobs ran beside it (ask: Job).
### 2.2 What it does NOT do
It does not stop, refile or reprioritise a job, reads no process table, does not call a day built (BUILT_D.ok does), and does not judge which neighbour caused the slowness (ask: Not its job).
### 2.3 Users and how they use it
| user | how (runner job, page, chain, live service) | what they read |
|---|---|---|
| baker | P5, one command per late day | SLOW_DAY.parquet and the printed lines |
| the procedure keeper | W4 when a day is late | the same |
### 2.4 Done means
On 7 Dec against 6 Dec it gives feedday 5.3, price 8.8, pull_g_m 4.8, gdelt 3.0, swap 1.3, with the dailycommit job in beside of feedday, price and l0, matching ops/incidents/2026-12-08_slow_build_20261207.md, one day in under 2 s (ask: Accepted when, Speed budget).

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
| id | the tool must | test |
|---|---|---|
| F1 | refuse a day with no STATE_ROOT/DAY/LOG.txt, exit 2, no parquet | the tester's Example 3 test |
| F2 | one row per step with a FILED line, the LAST job filed, earlier jobs in tries | T2 tests |
| F3 | seconds from the status file seconds=, or now minus the runner.log START for a running job | Examples 1 and 2 |
| F4 | ref_seconds only for a ref-day job with exit 0, ratio 1 decimal, empty when either is empty | Example 1, planted copy |
| F5 | default ref day: newest earlier day with BUILT_D.ok, at most 14 days back | T2 tests |
| F6 | beside: every other lane job overlapping the step job, the day's own step jobs excluded | Example 1 |
| F7 | runner.log local time turned to UTC with the Mac zone rules for that date | Example 2 |
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | under 2 s per day, limit 60 s (ask: Speed budget) | T3 run time |
| N2 | memory peak | N/A: about 25 small text files and 31 runner logs, no number in the ask | none |
| N3 | disk written per run | one small parquet | T3 |
| N4 | cores | 1 | none |
| N5 | same output every time | same parquet on a re-run with the same --now | T2 test |
| N6 | availability (live services only) | N/A: not a live service | none |
| N7 | read only | nothing outside OUT_DIR is written | T2 test |
### 3.3 Constraints
Runs with testlab/.venv/bin/python -B, the B4 imports pyarrow, pyarrow.parquet, re, time, calendar, argparse, pathlib, plus sys (stderr and the exit code). No process table (ps is refused to the seats).
### 3.4 Owner laws that apply (quote each with its date)
read and write as fast as possible, read the data once, fast formats only, parquet, no text (R15, R15b). : all tools made for real cases (REAL DATA).

## 4. Context
```
 STATE_ROOT/DAY/LOG.txt + RUNNER_ROOT/Q_*/logs/*.status + RUNNER_ROOT/Q_*/runner.log + BUILT_ROOT  -->  [ job_slow_check ]  -->  OUT_DIR/SLOW_DAY.parquet  -->  baker P5, keeper W4
```
| neighbour | direction | what passes | contract (file, schema, sha16) | owner seat |
|---|---|---|---|---|
| build_day_v1 state LOG.txt | in | steps, jobs, lanes | text lines, answers.toml input 1 | the build |
| runner status files | in | started, ended, seconds, exit | key=value lines, answers.toml input 2 | the runner |
| runner.log of each lane | in | START and END lines, local time | answers.toml input 3 | the runner |
| BUILT markers | in | presence only | BUILT_D.ok | the build |
| SLOW_DAY.parquet | out | one row per step | answers.toml output_row | baker |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
| input | setting key | path (relative to its root) | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| state log | --state-root | DAY/LOG.txt | text, UTC ISO first word | about 25 lines | exists, else refuse (F1) | N/A: written by the build |
| status files | --runner-root | Q_LANE/logs/JOB_*.status | key=value text, unix s | about 25 files | absent means running or not started | N/A |
| runner logs | --runner-root | Q_LANE/runner.log | text, local time | 31 lanes | absent lane log is skipped | N/A |
| built markers | --built-root | BUILT_D.ok | presence | tiny | exists | N/A |
### 5.2 Outputs
| output | where (OUT, never inside the home or volat_release) | format | fields (DATA_DICTIONARY.tsv) | who reads it |
|---|---|---|---|---|
| SLOW_DAY.parquet | --out (ops/baker/slow on the lab) | parquet | step, job, seconds, running, ref_seconds, ratio, beside, tries (answers.toml output_row) | baker |
### 5.3 Time
All times inside are int64 unix seconds UTC. LOG.txt is UTC ISO, status files are unix seconds, runner.log is local time turned to UTC per date. --now (UTC ISO ending Z) is optional, because the ask's Example 1 and Example 3 calls give none: when it is given it is the only clock (a running job's age is now minus start, and the output repeats exactly); when it is left out, now is the time of the run in UTC seconds, read once at start (time.time), and only a running job's seconds depend on it. Lookahead: N/A, a check of past job times.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| job filed, not started | seconds, ratio empty, running no | a guessed time |
| ref step failed or missing | ref_seconds, ratio empty | a zero |
| no neighbour | beside empty | a made-up job |
| no state LOG.txt | stderr "DAY: no state LOG.txt; nothing measured", exit 2 | a parquet |

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
| layer | holds | input | output | contract (each a test, section 12.3) |
|---|---|---|---|---|
| L1 settings | parse_args | the command line | roots, day, ref day, now | no path typed in the code (R13) |
| L2 readers | read_state_log, read_status, local_to_utc, read_runner_log, class Runner (lanes, status_of, log_of: each lane's files read once), find_ref_day; utc_seconds for --now | paths | values as stored | read only |
| L3 compute | job_times, ratio_of, neighbours, beside_of, build_rows | readers' values | rows | one definition per quantity |
| L4 writers | write_table, print_summary | rows | parquet, stdout | one write at the end |
| L5 entry | main | arguments | exit 0 / 2 | refuses before any output |
### 6.2 Components
```
main -> parse_args, utc_seconds -> find_ref_day -> read_state_log(day, ref) -> Runner -> build_rows -> neighbours (Runner.log_of -> read_runner_log -> local_to_utc; Runner.status_of -> read_status) -> job_times, ratio_of, beside_of -> write_table, print_summary
```
### 6.3 The quantity register (one definition each)
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| seconds | job_slow_check.job_times | s | status seconds or now minus START | seconds |
| ratio | job_slow_check.ratio_of | none, 1 decimal | seconds, ref_seconds | ratio |
| beside | job_slow_check.beside_of | text | lane job windows | beside |
| local to UTC | job_slow_check.local_to_utc | unix s | runner.log time | none |
### 6.4 Processes, threads and limits
One process, no thread, no child process, ends in seconds.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| a missing input | no state LOG.txt: refuses before any output, names it | 2 | stderr |
| a failed step or check | an unreadable file stops the run, nothing written | 2 | stderr |
| done | parquet written, one line per step printed | 0 | stdout |
### 6.6 Speed and memory design
Each lane's runner.log is read once, only START and END lines kept; status files are read once each; one parquet write at the end. No cache.
### 6.7 Same output every time
Rows in LOG.txt order of each step's first FILED line, beside sorted by start then job, ratio rounded to 1 decimal; with the same --now the output is the same.
### 6.8 Extension
N/A: one tool, one table; a new lane is found by listing the Q_ folders, no code change.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments (each with its rule) | writes | exit codes |
|---|---|---|---|---|
| check | N/A: no subcommands | none | nothing | none |
| units | N/A: tests run by testlab/k test | none | nothing | none |
| run | the card's command, below | --day required; --ref-day optional (default: newest earlier BUILT marker, at most 14 days back); --now optional in the code (parse_args default None: the run's time, read once by time.time in main), the card writes it always; --state-root, --runner-root, --built-root, --out required | OUT_DIR/SLOW_DAY.parquet | 0 / 2 |

The card's one command, word for word:

testlab/.venv/bin/python -B testlab/tools/job_slow_check/src/job_slow_check.py --day YYYYMMDD [--ref-day YYYYMMDD] --now YYYY-MM-DDTHH:MM:SSZ --state-root STATE_ROOT --runner-root RUNNER_ROOT --built-root BUILT_ROOT --out OUT_DIR (ask: Input day, ref_day, now; Generic: any day with a state folder, any reference day, any lane in the runner folder, the roots (state notes, runner, markers) and the clock as arguments, R13: none typed in the code. On the lab today STATE_ROOT is ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/build_day_v1, RUNNER_ROOT ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner, BUILT_ROOT ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built, OUT_DIR ops/baker/slow, ask: Speed budget, Writes. --now is required, with no default, since the clock is an argument; --ref-day left out takes the default of ask: Steps inside the tool 1)
| read | N/A: the parquet is read by baker | none | nothing | none |
| submit | N/A: run by baker, not filed as a job | none | nothing | none |
### 7.2 Files and APIs other tools read
SLOW_DAY.parquet with the columns of 5.2, types as answers.toml output_row (job, step, running, beside, tries text, seconds and ref_seconds int64, ratio float64).
### 7.3 TOOL.json
N/A: the test lab keeps the command in answers.toml and the keeper card.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv | Apache-2.0 |
### 8.2 Code rules
docs/CODING.md and the keeper rules R1-R16: no machine path, no date text in code, run with -B, pyright and ruff clean, small named functions with docstrings.
### 8.3 Shared code and copies (H1-H3, H17, 0d)
N/A: testlab/base holds no function yet (B3 shared_base row); no copied code.

## 9. Where everything is placed
### 9.1 The home (dev tree: testlab/tools/job_slow_check)
```
job_slow_check/  SCOPE.md ARCHITECTURE.md answers.toml decisions.toml  src/job_slow_check.py (the only file of src/)  tests/ (the tester's)
```
### 9.2 Outside the home
| what | where |
|---|---|
| run folders, ledger | --out, ops/baker/slow on the lab |
| caches | N/A: none |
| live outputs (services) | N/A: none |
| runner jobs | N/A: run by baker directly |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --day | the build day | 20261207 | yes |
| --ref-day | the day compared with | 20261206 | no |
| --now | the age clock, UTC ISO Z; left out: the time of the run, read once (Examples 1 and 3 give no --now) | 2026-12-08T08:56:00Z | no |
| --state-root, --runner-root, --built-root, --out | the roots and the output folder | see answers.toml command | yes |

## 11. Running it on the Mac
### 11.1 Runner job
N/A: a one-command check run by baker in P5, under 2 s; no runner job.
### 11.2 Live services (if any)
N/A: not a live service.

## 12. Tests (written first; small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| all | the tester's tests/ (written at T2, never read before B7) | made-up tables copying the real sample schema | F1-F7 | testlab/k test |
### 12.2 Proof of meaning
The incident table of 7 Dec against 6 Dec is the golden answer; 5 Dec against 4 Dec and 6 Dec against 5 Dec give ratios near 1 (ask: Generic). Proven at T3, receipt receipts/receipts.parquet (the tester's tests and the keeper's test_real_* run, B7 and T3 ticked).
### 12.3 Guards (each contract of section 6 as a test)
| guard | proves | how |
|---|---|---|
| paths | no machine path in code | keeper level 1 (R13) |
| mutants | the tests catch planted faults | the planted lane copy with one status seconds tripled gives a ratio near 3, nothing else changed; mutmut at T3 |
| type check | zero errors | pyright in testlab/k check |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
Timed at T3 on the real 7 Dec build: under 2 s, limit 60 s.

## 13. Release and install (H20-H22, the seven steps of H21)
| step | command | where | proof |
|---|---|---|---|
| 1 change | B7 build | testlab/tools/job_slow_check | testlab/k test |
| 2 edition | B8 register | the keeper | receipts/receipts.parquet |
| 3 install | the owner's release | released by the owner | N/A for the builder |

## 14. Operations
### 14.1 Watching it
baker reads the printed lines and the parquet in P5.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| no state LOG.txt | exit 2, stderr | nothing written | check the day |
| lane log missing | that lane gives no neighbour | rows still written | N/A |
| disk full | write error, exit 2 | no parquet | free space |
### 14.3 Runbook
The command of 7.1 with the lab roots of answers.toml.

## 15. Safety
Read only: nothing is stopped, refiled or deleted; it writes only OUT_DIR/SLOW_DAY.parquet.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract and the decisions with sources |

## 17. Decisions (one row per decision; the reasoning kept)
| id | decision | options considered | why this one (trade-off) | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | the LAST job filed per step, earlier in tries | first / last | ask Meanings decided | a retried step shows its final try | ask, lab owner 8 Dec |
| D2 | runner.log local time to UTC with the Mac zone rules (time.mktime) | fixed +1 / zone rules | ask Meanings decided | summer time right | ask, lab owner 8 Dec |
| D3 | beside: every overlapping lane job, own steps excluded | all / filtered | ask Meanings decided | no judgement of cause | ask |
| D4 | slow means ratio at or above 2, printed only | none / 2 | ask Meanings decided | parquet keeps every ratio | ask, lab owner 8 Dec |
| D5 | ref step failed or missing: ref_seconds empty | zero / empty | ask Meanings decided | no false ratio | ask |
| D6 | default ref day: walk back at most 14 days to a BUILT marker | fixed / walk | ask Steps 1 | none found: ref empty | ask |
| D7 | filed but not started: seconds empty, running no | guess / empty | ask Never recompute | no guessed time | ask |
| D9 | --now optional; left out, now is the time of the run read once | required / optional with the run time | ask Examples 1 and 3 call with no --now; ask Input: now is the clock for a running job's age | only a running job's seconds change between runs without --now | ask |
| D8 | ratio rounded to 1 decimal, empty when either is empty | raw / rounded | ask Steps 6 | matches the incident table | ask |

## 18. Words used (one definition each)
| word | means |
|---|---|
| step | a name in a LOG.txt FILED line (feedday, price, l0, ...) |
| job | the J number of a FILED line |
| lane | a Q_ folder under the runner root |
| reference day | the day compared with |
| running | the job has a START line and no status file |

## 19. Risks, open questions, what to revisit
| item | kind (risk / question / revisit) | when it is decided | who |
|---|---|---|---|
| row order (first FILED line order) and beside order (start, then job) have no source in the ask | question | B7 judge | the judge |
| a status file with no exit 0 on the day itself: seconds still taken from seconds= (only ref needs exit 0) | question | B7 judge | the judge |
| runner.log lines of the two days' window only: the window edges are not given | question | B7 judge | the judge |
| the 14-day walk back reads BUILT markers only, never the lab days | risk | T2 | tester |

## 20. Release checklist (ticked with evidence before step 5 of section 13)
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional and non-functional requirement has a test that passed (job numbers)
- [ ] Guards of 12.3 all pass; mutants all caught
- [ ] Proof of meaning: the independent answer and the rebuild of a known real result EQUAL
- [ ] Performance measured on the full workload within section 3.2 (job number)
- [ ] Tests from the install with the dev tree and GitHub forbidden: check, units, one real run, ISOLATION OK
- [ ] Docs of section 16 up to date in this edition; the agent card set passed a blind agent
- [ ] 2 reviews answered point by point
- [ ] RUN_PROOF.md and BASELINE.tsv written; the same RELEASE sha16 in home, install and GitHub
