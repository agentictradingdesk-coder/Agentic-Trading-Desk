# ARCHITECTURE: swings_order_fix V0.2 (builder3, 2026-12-09; status: REGISTERED at B8, equal to the code)

Sources used: testlab/tools/swings_order_fix/ASK.md (request, design, lab owner rulings 1-34), SCOPE.md, answers.toml, decisions.toml,
the producer ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code/six_layers_v0_1.py (swings_one), testlab/keeper/RULES.md, and the code
src/swings_order_fix.py and src/settings.json as they stand at B8.

The code as built (B8). The command (answers.toml, word for word):
```
python src/swings_order_fix.py --coin <COIN> [--days YYYYMMDD,...] --out <root> [--link]   (writes <root>/numbers/SWINGS_V0_2/<COIN>/SWINGS_NUM.parquet and <root>/SWINGS_V0_2/coin=<COIN>/day=<D>/SWINGS.parquet; the run for the lab is --out ${DATA_DRIVE}/LAB_DATA/ONE_PLACE --link, which links TABLE/coin=<COIN>/day=<D>/SWINGS.parquet to V0_2 with a receipt and leaves SWINGS_V0_1 as it is)
```
Every file of src/:
| file | holds |
|---|---|
| src/swings_order_fix.py | the one command: every function below |
| src/settings.json | the guard folder, key guard (placed by the lab owner, ruling 6; read by load_guard, ruling 5 point 1) |

Every def of src/swings_order_fix.py:
| def | layer | does |
|---|---|---|
| Refused | L5 | the exception for a refusal before any output (exit 2) |
| load_guard | L1 | reads settings.json, puts the guard folder on sys.path, imports guard_v9g |
| dash, d0_of | L1 | YYYYMMDD to the guard's form, and to unix s of 00:00Z |
| plan_days | L1 | asked days and the CONTEXT_DAYS allowed days before each one (ruling 29); refuses a coin or day not allowed |
| read_days | L2 | reads the days through guard_v9g.open_numbers, one call per day, sorted by t; refuses a missing column |
| legs_of | L3 | legs, their directions and confirming rows from the stored dials |
| Bars (best, px, unread) | L3 | the minute bars, the extreme of a span, a minute on a day not allowed (rulings 16, 18, 26) |
| allowed_days, guard_allowed | L3 | the coin's allowed days from guard_v9g.ALLOWED_CD (ruling 26 point 2) |
| better | L3 | one bar strictly more extreme than another |
| place, legs_conf, floor_of, ceil_of, last_known | L3 | first placement of the points and their span bounds (rulings 12, 18, 19) |
| repair | L3 | moves each known point to the extreme of its span until none moves (rulings 12, 19, 26) |
| Out (put) | L3 | the rebuilt points of one size per row |
| extreme_points | L3 | the points of every row from bars up to that row |
| list_bad | L3 | rows whose point list is out of order (ruling 4) |
| build | L3 | the new point columns per size (ALLOWED set by run, ruling 27) |
| counts | L3 | bad lists of V0_1 and V0_2 on the asked rows |
| clock_mismatch | L3 | days whose minutes differ from the MID file's |
| write_parquet | L4 | one write through a .tmp file and a rename |
| leg_text, lines_of | L4 | the table lines, one per minute and size, edition SWINGS_V0_2 |
| write_all | L4 | numbers of the asked days, lines per day, links with --link |
| write_receipt | L4 | one receipt parquet per run under OUT/SWINGS_V0_2/receipts |
| run | L5 | the one command: read, rebuild, write, receipt |
| main | L5 | arguments and exit codes 0, 2, 3 |

Proven: the tester's tests passed at B7 (proven at B7, receipt receipts/receipts.parquet); the tests, mutants and real tests passed at
T3 (proven at T3, receipt receipts/receipts.parquet).

## 1. Identity
| field | value |
|---|---|
| tool | swings_order_fix (test lab home testlab/tools/swings_order_fix) |
| version | V0.2 of the swing points: edition SWINGS_V0_2 (V0_1 kept as it is) |
| area | Metric_Production |
| owner seat | builder3 (code), tester3 (tests) |
| reviewers | the keeper's independent review at B5 and B6, and the tester at T1 to T3 |
| status | registered at B8 of the keeper |
| asked by | the lab owner for Sleuth (STRATEGY), 09 Dec 2026 13:02Z, priority 1 (ASK.md Requester) |
| related | upstream six_layers_v0_1.swings_one and guard_v9g, downstream the sequence reader (levels) and Sleuth's minute picture |

## 2. Purpose and scope
### 2.1 The question it answers
Where were the last swing highs and lows before a minute, for each size, with the four points (start, p1, p2, p3) strictly falling
in time, kinds alternating and each the extreme minute bar of its span. SWINGS_V0_1 gives 282 bad minute-sizes today (ASK.md Example 2).
### 2.2 What it does NOT do
- No new swing sizes or definitions: the register dials C13 stay the source of which legs exist (ASK.md Not its job, ruling 1 point 1).
- Never overwrites SWINGS_V0_1 (ASK.md Not its job).
- No row for a day outside guard_v9g ALLOWED_CD (ASK.md Example 3).
- No trading decision: location only, read by the sequence reader and Sleuth (ASK.md Who uses it).
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| sequence reader (levels) | reads the numbers file per coin | start/p1/p2/p3 _px_ and _t_ per size |
| Sleuth (STRATEGY) minute picture | reads TABLE lines per coin-day | the SWINGS_V0_2 lines, column small, medium or large |
### 2.4 Done means
282 bad minute-sizes become 0, and every point in a sample of 50 random minutes is the extreme bar of its span, recounted on 3-second
prices (ASK.md Accepted when). Example 1: BTC 2026-01-02 12:07Z size large, the 31 Dec 14:09-14:10Z point is a HIGH within 0.05% of
89,152.1, the top of 31 Dec 12:00-17:30Z (rulings 1-3). Speed: 300 s per coin at most (ASK.md Speed budget).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | give point times strictly falling: start after p1 after p2 after p3, for every known point | the tester's order test (tests/) |
| F2 | give kinds alternating, and no high below a neighbouring low | the tester's kind test |
| F3 | make every point the extreme bar of its span: a high the highest C13.S02 bar between the lows around it, a low the lowest C13.S03 bar | the tester's recount test |
| F4 | write NaN and t -1 for a point whose minute is not found on a bar, never a guessed minute | the tester's unknown-point test |
| F5 | refuse a day not in ALLOWED_CD with no row | the tester's refusal test (Example 3) |
| F6 | never write into SWINGS_V0_1, and write the new edition SWINGS_V0_2 | the tester's edition test |
| F7 | pass Example 1 on real BTC data | test_real_ tests of the tester |
| F8 | write a receipt with the receipt fields of answers.toml, the cause line included | the tester's receipt test |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | 300 s per coin, all days | the keeper's real run and the receipt field secs |
| N2 | memory peak | one coin's minute series in memory, under 2 GB | the keeper's real run |
| N3 | disk written per run | one numbers parquet per coin and one table file per coin-day | receipt lines_written |
| N4 | cores | 1 | the code: no process pool |
| N5 | same output every time | byte-identical on a re-run | the tester's re-run test |
| N6 | availability | N/A: a batch tool, not a live service | - |
| N7 | parquet in, parquet out | no text output file | level 1 of the keeper |
### 3.3 Constraints
The Mac mini, the keeper's Python env (testlab/.venv), the sandbox (no process pool, no internet), the lab stores read only through
guard_v9g, the WDBLACK disk as the lab store root.
### 3.4 Owner laws that apply
Rules R3 R6 R7 R9 R12 R15 R15b of testlab/keeper/RULES.md (ASK.md Rules that apply). Never delete and never overwrite an edition (ASK.md
Not its job). Real data always (role file, REAL DATA, ALWAYS). Read and write as fast as possible, read the data once, parquet only
(ASK.md Speed budget).

## 4. Context
```
 SWINGS_V0_1/COIN/SWINGS_NUM.parquet + MID_COIN.parquet  -->  [ swings_order_fix ]  -->  SWINGS_V0_2 numbers + table lines  -->  sequence reader, Sleuth
              (read through guard_v9g)                                                    (+ receipt, + link of TABLE)
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| guard_v9g (volat_release TestLab day_guard current) | in | ALLOWED_CD, open_numbers, prices | the guard's day edges, day d0 owns (d0, d0+86400] | lab |
| SWINGS_V0_1/COIN/SWINGS_NUM.parquet | in | t, close, high, low, dials, old points | answers.toml input, receipts/real_sample_schema.parquet | lab producer |
| MID_COIN.parquet | in | t, mid | minute clock check only | lab |
| SWINGS_V0_2 numbers and lines | out | the fixed points | answers.toml output_row | this tool |
| TABLE/coin=COIN/day=D/SWINGS.parquet | out | a link to V0_2 with a receipt | V0_1 kept | this tool |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| swing numbers V0_1 | --coin | numbers/SWINGS_V0_1/COIN/SWINGS_NUM.parquet under ${DATA_DRIVE}/LAB_DATA/ONE_PLACE | parquet, SWINGS_V0_1 | one file per coin | every needed column present, else refuse | six_layers_v0_1, not this tool |
| mid minutes | --coin | numbers/MID_COIN.parquet | parquet | one file per coin | t and mid present | not this tool |
| allowed days | - | guard_v9g ALLOWED_CD | guard | - | days outside refused | - |
| 3-second prices | - | guard_v9g G.prices | guard | - | only in the tests recount | - |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| numbers | OUT/numbers/SWINGS_V0_2/COIN/SWINGS_NUM.parquet | parquet | as SWINGS_V0_1: t, close, high, low, dir/age/size/back per size, start/p1/p2/p3/ext _px_ and _t_ per size | sequence reader |
| lines | OUT/SWINGS_V0_2/coin=COIN/day=D/SWINGS.parquet | parquet | the 15 MAIN columns of V0_1's table form, edition SWINGS_V0_2 | Sleuth |
| receipt | the receipt tool's parquet | parquet | answers.toml receipt_fields | keeper, tester |
### 5.3 Time
Every t is int64 unix seconds UTC, the END of the minute. Day d0 owns minutes (d0, d0+86400], so a minute ending at 00:00 belongs to the
day before (guard_v9g). A point at minute t uses only bars at or before the minute's confirmation as the dials C13 give it: the span of
a point is bounded by the points around it, all at or before the row's minute. No bar after the row's t is read for that row.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| a point whose minute is not found on a bar | price NaN, time -1 | a guessed minute |
| a day not in ALLOWED_CD | refused by the guard, no row | a row of zeros |
| a needed input column missing | refusal naming the column, exit 2 | a filled column |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 settings | load_guard, plan_days, dash, d0_of | argv, src/settings.json | coin, asked and context days, out, link | no machine path in code; the guard folder in settings.json |
| L2 readers | read_days | guard_v9g open_numbers | columns as stored | read only, one call per day |
| L3 compute | legs_of, Bars, place, repair, extreme_points, build, list_bad, counts, clock_mismatch | readers' values | fixed points per minute and size | one definition per quantity |
| L4 writers | write_parquet, lines_of, leg_text, write_all, write_receipt | L3 | parquet files and links | never overwrite V0_1 |
| L5 entry | main, run | arguments | exit codes 0 / 2 / 3 | refuses before any output when an input is missing |
### 6.2 Components
```
main -> run -> load_guard -> plan_days -> read_days (guard_v9g, SWINGS_V0_1) -> build: legs_of, extreme_points (place, repair)
     -> counts (list_bad) -> clock_mismatch (read_days of MID_COIN) -> write_all (lines_of, links) -> write_receipt
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs | card name |
|---|---|---|---|---|
| leg boundaries per size | swings_order_fix.legs_of | unix s | dir, age per size | register C13 dials, rule OUR_RULE_C10_LEGS_V1 |
| point price and time | swings_order_fix.extreme_points | USD, unix s | high, low, leg boundaries | start, p1, p2, p3 |
| list out of order | swings_order_fix.list_bad | count | four points | ASK.md Meanings decided, ruling 4 |
### 6.4 Processes, threads and limits
One process, one thread. The keeper's run limit stops it. No pool (the sandbox refuses ProcessPoolExecutor).
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| a missing input or column | refuses before any output, names it | 2 | stderr, receipt |
| a day not allowed | the guard refuses it, no row | 2 | stderr |
| a failed read or write (OSError) | stops, keeps what was written, says FAILED | 3 | stderr |
| done | writes receipt | 0 | receipt |
### 6.6 Speed and memory design
Each source parquet read once per coin with named columns only, the per-coin minute series kept in numpy arrays and used for every
size and minute. The extreme of a span is found on the arrays by index range (argmax of high, argmin of low). Measured at B7 on BTC.
### 6.7 Same output every time
Rows sorted by t, then size. No wall clock in any data column (secs only in the receipt). No random draw in the tool.
### 6.8 Extension
A new coin needs nothing: any coin of guard_v9g.COINS. A new edition is a new folder name, never a change to V0_2.

## 7. Interfaces
### 7.1 The one command
```
python src/swings_order_fix.py --coin <COIN> [--days YYYYMMDD,...] --out <root> [--link]   (writes <root>/numbers/SWINGS_V0_2/<COIN>/SWINGS_NUM.parquet and <root>/SWINGS_V0_2/coin=<COIN>/day=<D>/SWINGS.parquet; the run for the lab is --out ${DATA_DRIVE}/LAB_DATA/ONE_PLACE --link, which links TABLE/coin=<COIN>/day=<D>/SWINGS.parquet to V0_2 with a receipt and leaves SWINGS_V0_1 as it is)
```
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| run (the one command) | rebuilds the points of one coin | --coin, --days, --out, --link | numbers, lines, link, receipt | 0 / 2 / 3 |
### 7.2 Files and APIs other tools read
The numbers file keeps V0_1's columns and types (answers.toml output_row), so a reader switches edition by folder name only.
### 7.3 TOOL.json
N/A: the test lab's card is answers.toml and the keeper's state, written at B8.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the keeper env testlab/.venv | keeper | PSF |
| numpy, pyarrow | as installed in testlab/.venv | B4 import list | BSD, Apache 2.0 |
| guard_v9g | volat_release TestLab day_guard current | imported by name from the folder in src/settings.json (load_guard) | lab |
### 8.2 Code rules
docs/CODING.md and level 1 of the keeper: run with -B, pyright clean, ruff clean, functions small, docstrings with inputs, outputs and
refusals, no machine path but the guard's.
### 8.3 Shared code and copies
| copy in the home | source | role | sha16 | patched |
|---|---|---|---|---|
| none | six_layers_v0_1.py is read for the cause, not copied | - | - | no |

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/swings_order_fix/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/swings_order_fix.py      the one command
  src/settings.json            the guard folder (key guard)
  tests/                       the tester's tests (never edited by the builder)
  receipts/                    the keeper's receipts
```
### 9.2 Outside the home
| what | where |
|---|---|
| numbers | OUT/numbers/SWINGS_V0_2/COIN/SWINGS_NUM.parquet |
| lines | OUT/SWINGS_V0_2/coin=COIN/day=D/SWINGS.parquet |
| link | OUT/TABLE/coin=COIN/day=D/SWINGS.parquet, only with --link |
| receipt | OUT/SWINGS_V0_2/receipts/COIN_stamp_pid.parquet |
| caches | none |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --coin | one coin of guard_v9g.COINS | BTC | yes |
| --days | allowed days, comma list | 20260102 | no, default every allowed day |
| --out | root to write under | a scratch folder in tests, the lab root for the lab run | yes |
| --link | link TABLE to V0_2 | flag | no |
Unknown arguments refused by argparse.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: the test lab runs it through the keeper (k test, k check); the lab run is the one command above.
### 11.2 Live services
N/A: a batch tool.

## 12. Tests
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| all | the tester's tests/ (written at T1 to T3) | tables copying receipts/real_sample_schema.parquet | F1 to F8 | k test |
### 12.2 Proof of meaning
Recount of each point from C13.S02 and C13.S03 bars and from 3-second prices (G.prices), on two coins and two days not in the examples
(ASK.md Generic, a recount in the tests).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| paths | no machine path outside the guard | level 1 R3 |
| type check | zero errors | pyright in level 1 |
| same output | re-run byte-identical | the tester's re-run test |
| mutants | the tests catch planted faults | the keeper's mutants at T3 |
| real data | runs on the real stores | test_real_ tests in the keeper's real run |
### 12.4 Change and refactor gate
The V0_1 and V0_2 points side by side on BTC: bad lists 282 to 0 (receipt fields lists_out_of_order_v0_1, lists_out_of_order_v0_2).
### 12.5 Performance
The keeper's real run: secs per coin in the receipt, against 300 s.

## 13. Release and install
| step | command | where | proof |
|---|---|---|---|
| 1 change | edit src at B7 | testlab/tools/swings_order_fix | k test |
| 2 register | k check at B8 | keeper | keeper receipt |
| 3 to 7 | N/A: the release to volat_release is the owner's | - | - |

## 14. Operations
### 14.1 Watching it
The receipt per run: lists out of order before and after, points not known, clock mismatch days, secs.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| input missing | exit 2 | nothing written | rebuild V0_1 with six_layers_v0_1 |
| run too slow | secs over 300 | receipt says so | redesign before the full run |
| disk full | exit 3 | stops, says which step | free space, rerun |
### 14.3 Runbook
Normal run and re-run: the one command of 7.1 per coin. Rollback: point TABLE back to V0_1, which is never changed.

## 15. Safety
Never overwrite SWINGS_V0_1, never delete. Never read data from 1 Jun 2026 on: days only from guard_v9g ALLOWED_CD. Raw data never changed.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | the request, design and rulings |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract |
| decisions.toml | every design decision with its source |

## 17. Decisions
| id | decision | options considered | why this one | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | every point is the extreme minute bar of its own span | keep V0_1 points, recount | ruling 1 point 2 | V0_1 values replaced where wrong | lab owner ruling 1, 2026-12-09 13:05Z |
| D2 | legs come from the register dials C13 as stored | new swing rule | ASK.md Not its job | no new sizes | ASK.md |
| D3 | a point not found on a bar is NaN, t -1 | nearest minute | ASK.md Meanings decided | no guessed minute | ASK.md |
| D4 | out of order means a time not strictly before the next, or a high below a neighbouring low | time only | ASK.md Meanings decided | both checked | ASK.md |

## 18. Words used
| word | means |
|---|---|
| point | one of start, p1, p2, p3: a swing high or low with its price and minute end t |
| span | the minutes between the points either side of a point |
| size | small, medium or large: 0.25, 0.5 or 1 market dial (ruling 1 point 1) |
| minute end | t, unix seconds, the end of the minute bar |
| bad list | a minute-size whose points are out of order (ASK.md Meanings decided) |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| the exact line in swings_one that swaps kinds | decided at B7: lines 83, 98-101 and 108 (the CAUSE text), written in receipt field cause | B7 | builder |
| the minute bar may differ from Sleuth's 3-second top by the feed | risk | ruling 1 point 3 allows 0.05% | tester |
| decisions sourced to rulings or ask lines with no owner message id | question | the lab owner, by a ruling citing the owner's message | lab owner |
| speed on all days of a coin | revisit | B7 measure on BTC | builder |

## 20. Release checklist
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional and non-functional requirement has a test that passed (job numbers)
- [ ] Guards of 12.3 all pass; mutants all caught
- [ ] Proof of meaning: the independent answer and the rebuild of a known real result EQUAL
- [ ] Performance measured on the full workload within section 3.2 (job number)
- [ ] Tests from the install with the dev tree and GitHub forbidden: check, units, one real run, ISOLATION OK
- [ ] Docs of section 16 up to date in this edition; the agent card set passed a blind agent
- [ ] 2 reviews answered point by point
- [ ] RUN_PROOF.md and BASELINE.tsv written; the same RELEASE sha16 in home, install and GitHub
