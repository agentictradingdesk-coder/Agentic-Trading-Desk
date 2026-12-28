# ARCHITECTURE: yday_high_fix V0.1 (test lab, builder4, 9 Dec 2026; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | yday_high_fix (testlab/tools/yday_high_fix) |
| version | V0.1 |
| area | Metric_Register |
| owner seat | test lab builder (builder4), held by the step keeper |
| reviewers | the keeper's independent reviewer at each step, the tester (T1-T3) |
| status | DRAFT |
| asked by | Lab owner for Sleuth (STRATEGY), 09 Dec 2026 13:02Z (ASK.md, Requester) |
| related | reads REG_COIN.parquet and MID_COIN.parquet (register_store_v0_2.py builds REG), guard_v9g; read by sequence_reader LEVELS (YDAY_HIGH/LOW, TODAY_HIGH/LOW) |

## 2. Purpose and scope
### 2.1 The question it answers
Where are yesterday's and today's high and low, as a % distance from the minute's close, when yesterday is the full previous UTC day including its last minute (ASK.md Job). It also names which series and day end the old C11 producer used (the cause).
### 2.2 What it does NOT do
- No change to the reader's LEVELS logic (ASK.md Not its job); the reader is pointed at the new edition by its own tool.
- Never overwrites the current REG files; it writes a new edition REGFIX_C11_V0_1 beside them (ASK.md Not its job).
- No other register column is recomputed (ASK.md Design, Never recompute).
### 2.3 Users and how they use it
| user | how (runner job, page, chain, live service) | what they read |
|---|---|---|
| sequence reader LEVELS | reads the numbers edition per coin | C11.S01, C11.S02, C11.S06, C11.S07 per minute |
| Sleuth (STRATEGY) | the minute picture | above or below yesterday's and today's high and low |
### 2.4 Done means
On all 5 coins and 30 random allowed days, yesterday's and today's high and low equal the 3-second recount to the tick (ASK.md Accepted when). Example 1: HYPE 2026-02-17 01:05Z yesterday high 31.253, C11.S06 = +0.0256.

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
| id | the tool must | test |
|---|---|---|
| F1 | yesterday high and low = max and min of 3-second prices in (d0-86400, d0], last minute included | tester's test for Example 1 and 2 |
| F2 | today high and low = max and min of 3-second prices in (d0, t] | tester's today test |
| F3 | % = (level - close) / close * 100, + = level above the close | tester's sign test |
| F4 | previous day not allowed: C11.S06 and C11.S07 NaN with the reason in why | tester's Example 3 test |
| F5 | one row per coin and minute t of the REG file on an allowed day, keys coin, t | tester's row test |
| F6 | never writes into the REG files, only into --out | tester's no-overwrite test |
| F7 | runs on the real stores for any coin of guard_v9g.COINS and any allowed day | test_real_ tests |
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | under 300 s per coin, all days (ASK.md Design, Speed budget) | receipt secs |
| N2 | memory peak | one coin's 3-second prices and minute rows in memory, under 2000 MB | B7 run |
| N3 | disk written per run | one parquet per coin, a few MB | out folder size |
| N4 | cores | 1 | the code has no pool |
| N5 | same output every time | byte-identical on a re-run (sorted by t, no wall clock in the parquet) | re-run test |
| N6 | availability (live services only) | N/A: not a live service | - |
| N7 | other | none | - |
### 3.3 Constraints
The keeper sandbox (no network, no lab writes beyond --out), the lab's Python with pyarrow and numpy, data read only through guard_v9g, no data from 1 Jun 2026 on (guard_v9g refuses it).
### 3.4 Owner laws that apply (quote each with its date)
Rules R3 R6 R7 R9 R12 R15 R15b (ASK.md Design, Rules that apply); "ALL TOOLS NEED TO BE MADE FOR REAL CASES FROM NOW ON"; parquet in, parquet out.

## 4. Context
```
 REG_COIN.parquet, MID_COIN.parquet, G.prices (via guard_v9g)  -->  [ yday_high_fix ]  -->  OUT/COIN.parquet  -->  sequence reader LEVELS, Sleuth
```
| neighbour | direction | what passes | contract (file, schema, sha16) | owner seat |
|---|---|---|---|---|
| REG_COIN.parquet | in | t and old C11 columns, the minute rows | answers.toml input | register store |
| MID_COIN.parquet | in | t, mid (USD) per minute end, the close | answers.toml input | lab numbers |
| guard_v9g G.prices | in | 3-second log prices and stamps | guard_v9g.py | day guard |
| register_store_v0_2.py | read as text | where the C11 producer comes from (the cause) | the file | register store |
| OUT/COIN.parquet | out | the fixed C11 values per minute | answers.toml output_row | this tool |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
| input | setting key | path (relative to its root) | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| REG_COIN.parquet | guard_v9g NUM | numbers/REG_COIN.parquet | parquet | tens of MB | guard open_numbers refuses a missing file or day | register_store_v0_2.py |
| MID_COIN.parquet | guard_v9g NUM | numbers/MID_COIN.parquet | parquet | a few MB | guard open_numbers | lab numbers build |
| 3-second prices | guard_v9g prices | guard's store | guard format | per day | guard refuses a day not allowed | day store |
### 5.2 Outputs
| output | where (OUT, never inside the home or volat_release) | format | fields (DATA_DICTIONARY.tsv) | who reads it |
|---|---|---|---|---|
| COIN.parquet | --out folder (register run: numbers/REGFIX_C11_V0_1) | parquet | t, coin, close, yday_high, yday_low, today_high, today_low, C11.S06, C11.S07, C11.S01, C11.S02, why | LEVELS, Sleuth |
| receipt | the lab receipt tool | parquet | coin, days_in, days_out, rows, nan_rows, nan_reasons, prices_read, cause, out_path, secs | keeper, tester |
### 5.3 Time
All UTC, int64 unix seconds. t is the END of the minute. Day d0 owns (d0, d0+86400]: a minute ending at 00:00 belongs to the day before. Yesterday is (d0-86400, d0]; today is (d0, t]. Only prices at or before t are used for today, so no lookahead; yesterday is a closed past day.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| previous day not allowed | C11.S06, C11.S07 NaN, why = previous day not allowed | a value from a partial day |
| no mid at t | all four NaN, why = no mid at t | a filled close |
| no 3-second price yet in (d0, t] | C11.S01, C11.S02 NaN, why = no price today yet | a zero |
| day not allowed or coin not in COINS | refused, exit 2, nothing written | a partial file |

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
| layer | holds | input | output | contract (each a test, section 12.3) |
|---|---|---|---|---|
| L2 readers | read_minutes, read_mid, read_prices | coin, days | minute t, mid, 3-second prices | read only through guard_v9g |
| L3 compute | day_levels, today_levels, distance | readers' values | highs, lows, % | one definition per quantity |
| L4 writer | write_out, write_receipt | L3 table | parquet | never overwrite REG |
| L5 entry | main | argv | exit 0, 2, 3 | refuses before output |
### 6.2 Components
```
main -> read_minutes, read_mid, read_prices -> day_levels, today_levels, distance -> write_out, write_receipt
```
### 6.3 The quantity register (one definition each)
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| yesterday high, low | day_levels | USD | 3-second prices in (d0-86400, d0] | C11.S06, C11.S07 levels |
| today high, low | today_levels | USD | 3-second prices in (d0, t] | C11.S01, C11.S02 levels |
| close | read_mid | USD | MID_COIN mid at t | close |
| distance | distance | % | level, close | C11.S01, S02, S06, S07 |
### 6.4 Processes, threads and limits
One process, one thread, started by the command; the keeper's time limit stops it.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| a missing input | refuses before any output, names it | 2 | stderr |
| a failed step or check | stops, keeps what was written, says which step | 3 | stderr |
| done | writes the parquet and receipt | 0 | receipt |
### 6.6 Speed and memory design
Each source parquet read once per coin, only the named columns. Prices read per day once; each day's max and min computed once and reused for every minute of the next day; today's running max and min by numpy maximum.accumulate over the minute ends.
### 6.7 Same output every time
Rows sorted by t; no wall clock in the parquet; float64 values as computed, no rounding.
### 6.8 Extension
A new level window would be one more function in L3 and one more column; nothing shared changes.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments (each with its rule) | writes | exit codes |
|---|---|---|---|---|
| run (the only one) | the fixed C11 values for one coin | --coin (one of guard_v9g.COINS), --days (optional, YYYY-MM-DD list, allowed days), --out (folder) | OUT/COIN.parquet and a receipt | 0 / 2 / 3 |

Command: `python src/yday_high_fix.py --coin <COIN> [--days YYYY-MM-DD,...] --out <dir>   (writes <dir>/<COIN>.parquet; the run for the register is --out ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/REGFIX_C11_V0_1)`
### 7.2 Files and APIs other tools read
OUT/COIN.parquet with the columns of answers.toml output_row; a change means a new edition folder.
### 7.3 TOOL.json
N/A: the test lab holds the command in answers.toml and the keeper's card.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | the lab's testlab env | testlab/.venv | PSF |
| pyarrow, numpy | as installed (pyarrow 25.0.0) | testlab/.venv | Apache 2.0, BSD |
### 8.2 Code rules
docs/CODING.md and the keeper's level 1 (ruff, pyright); no machine path in code beyond the guard's; small functions with docstrings.
### 8.3 Shared code and copies (H1-H3, H17, 0d)
| copy in the home | source (dev tree) | role | sha16 | patched (PATCHES_V.json) |
|---|---|---|---|---|
| none | guard_v9g.py loaded from volat_release by path | code | - | no |

## 9. Where everything is placed
### 9.1 The home (dev tree: testlab/tools/yday_high_fix)
```
yday_high_fix/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/yday_high_fix.py
  tests/   (the tester's)
```
### 9.2 Outside the home
| what | where |
|---|---|
| run folders, ledger | the --out folder |
| caches | none |
| live outputs (services) | none |
| runner jobs | none, the keeper runs it |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --coin | the coin | HYPE | yes |
| --days | allowed days to do | 2026-02-17 | no, all allowed days |
| --out | output folder | numbers/REGFIX_C11_V0_1 | yes |

## 11. Running it on the Mac
### 11.1 Runner job
N/A: run by the keeper and the lab owner as the one command.
### 11.2 Live services (if any)
N/A: no live service.

## 12. Tests (written first; small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| all | the tester's tests/ | made-up tables copying the real schema | F1-F7 | testlab/k test |
### 12.2 Proof of meaning
Example 1 and 2 against Sleuth's 3-second recount (31.253 at 23:59:39Z); two coins and two other days recounted from G.prices (ASK.md Generic).
### 12.3 Guards (each contract of section 6 as a test)
| guard | proves | how |
|---|---|---|
| type check | zero errors | pyright in level 1 |
| same output | a re-run is byte-identical | re-run test |
| mutants | the tests catch planted faults | the keeper's mutant run |
### 12.4 Change and refactor gate
N/A: a new tool, no old edition of it.
### 12.5 Performance
The receipt's secs per coin against 300 s.

## 13. Release and install (H20-H22, the seven steps of H21)
| step | command | where | proof |
|---|---|---|---|
| 1 change | build in the dev home | testlab/tools/yday_high_fix | testlab/k test |
| 2-7 | the keeper's later steps (B8, T-steps, release) | keeper | keeper receipts |

## 14. Operations
### 14.1 Watching it
The receipt per run.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| input missing | exit 2 | nothing written | rebuild the input |
| run too slow | secs over 300 | keeper flags it | redesign first |
| disk full | exit 3 | partial run stops | free space, re-run |
### 14.3 Runbook
The one command per coin, then point the reader at REGFIX_C11_V0_1.

## 15. Safety
Never writes the REG files or any raw data; reads only through guard_v9g; writes only into --out.

## 16. Documents of the tool
| file | holds |
|---|---|
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract |
| decisions.toml | the meaning decisions and their sources |

## 17. Decisions (one row per decision; the reasoning kept)
| id | decision | options considered | why this one (trade-off) | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | yesterday = (d0-86400, d0] | without the last minute | the ask's Job | the 23:59 high counts | lab owner ruling 2, testlab/rulings/yday_high_fix_2.md, 9 Dec 13:18Z |
| D2 | highs and lows from G.prices 3-second mid | minute bins | the ask's Accepted when | to the tick | lab owner ruling 2 |
| D3 | close = MID_COIN mid at t | last 3-second price | the ask's Data row | one close per minute | lab owner ruling 2 |
| D4 | today = (d0, t] | - | the ask's Output | no lookahead | lab owner ruling 2 |
| D5 | % = (level - close) / close * 100, + = level above the close | - | the ask's Output | one sign for all four | lab owner ruling 2 |
| D6 | NaN with why when the previous day is not allowed | a partial value | Example 3 | never a partial day | lab owner ruling 2 |

## 18. Words used (one definition each)
| word | means |
|---|---|
| d0 | the unix second of 00:00 UTC that opens the day |
| t | the END of a minute, unix seconds |
| close | MID_COIN mid at t |
| level | a high or low in USD |

## 19. Risks, open questions, what to revisit
| item | kind (risk / question / revisit) | when it is decided | who |
|---|---|---|---|
| MID close may differ from the 3-second last price at Example 1 (31.245) | risk | B7 | builder |
| which producer made the old C11 (the cause) | question | B7 | builder |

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
