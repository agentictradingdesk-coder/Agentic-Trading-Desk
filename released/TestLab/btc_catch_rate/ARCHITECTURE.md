# ARCHITECTURE: btc_catch_rate V0.1 (builder, 2026-12-08; status: registered at B8, equal to src/btc_catch_rate.py)

Every fact names its source: ASK.md (the request, the design, ruling 1), SCOPE.md, answers.toml (B5), decisions.toml, the B3 rows.

## 1. Identity
| field | value |
|---|---|
| tool | btc_catch_rate (testlab/tools/btc_catch_rate) |
| version | V0.1 (first edition, not released) |
| area | TestLab, for Scribe's hourly check |
| owner seat | builder (code), tester (tests), the keeper holds the steps |
| reviewers | the keeper's step reviewers and the tester at T3 |
| status | DRAFT |
| asked by | Scribe 2026-12-08 13:25Z, from the owner's question (ASK.md Requester) |
| related | reads the recorder's sealed hour files; read by Scribe's hourly line; neighbour price_from_aggtrade (Baker) |

## 2. Purpose and scope
### 2.1 The question it answers
For one sealed UTC day and hour and one symbol: how many trades Binance made (aggTrade) and how many the recorder caught in the trade stream, with missed and a percent (ASK.md Job; SCOPE.md).
### 2.2 What it does NOT do
| not this | who does it |
|---|---|
| rebuild PRICE or a lab day | Baker's price_from_aggtrade |
| read bookTicker, depth or other streams | nobody, by ask |
| write any file | nobody: it prints one line |
| judge whether a number is a fault | Scribe |
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| Scribe | the one command each hour, for the last sealed hour | the printed line |
### 2.4 Done means
20261207 hour 14 prints `20261207 14 made=770580 caught=768441 missed=2139 pct=99.7 late=no late_files=0`; hour 16 prints `20261207 16 made=702565 caught=307460 missed=395105 pct=43.8 late=no late_files=1`; an unsealed hour prints `unknown: hour not sealed` and exits non-zero (ASK.md Examples 1-3, ruling 1). One hour under 5 s (design Speed budget).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | refuse an unsealed hour: `unknown: hour not sealed`, exit 2, no number | Example 3 |
| F2 | refuse a missing hour file (`unknown: missing FILE`) and a bad day or hour (`unknown: bad argument WHAT`), exit 2 | planted missing file, bad arguments |
| F3 | made = sum of l - f + 1 over the symbol's aggregates, each a once; a repeated a with different f or l gives exit 3 | planted repeated and differing aggregate |
| F4 | caught = unique t of the symbol in the trade hour inside some kept [f, l] | planted t outside every range |
| F5 | missed = made - caught; pct one decimal; made = 0 gives `unknown: no SYMBOL aggregates in the hour`, exit 2 | planted empty symbol |
| F6 | late files not read by default, read on --late on both sides; late_files counted always | planted late file |
| F7 | any symbol, day, hour, root from arguments | second symbol on another sealed hour |
| F8 | real run on the real sealed hours 14 and 16 of 20261207 (REAL GATE) | test_real_ tests |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | one hour under 5 s | design Speed budget, tester with time |
| N2 | memory peak | two columns sets of about 300k rows, a few tens of MB | not measured, section 19 |
| N3 | disk written | 0 | it writes no file |
| N4 | cores | 1 | single process |
| N5 | same output every time | same line on a re-run | re-run test |
| N6 | availability | N/A: not a service | - |
| N7 | only needed columns read | symbol, a, f, l and symbol, t | R15b |
### 3.3 Constraints
testlab/.venv_analysis Python with pyarrow (design meaning 6); imports limited to the B4 list: argparse, sys, pathlib, numpy, pyarrow, pyarrow.parquet, pyarrow.compute.
### 3.4 Owner laws that apply
read once, fast formats only (design Speed budget). : tools made for real cases (REAL DATA rule). Rules R1 R3 R6 R7 R9 R10 R11 R13 R14 R15 R15b (card rules).

## 4. Context
```
 sealed/day=D/aggTrade/hour=HH.parquet --+
 sealed/day=D/trade/hour=HH.parquet -----+--> [ btc_catch_rate ] --> one line on stdout --> Scribe hourly check
 sealed/day=D/SEALED_DHH.ok (exists?) ---+
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| recorder sealed store | in | aggTrade symbol a f l; trade symbol t; seal mark | answers.toml input, real_sample | recorder |
| Scribe | out | one line | answers.toml output_row | Scribe |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how | rebuild if missing |
|---|---|---|---|---|---|---|
| seal mark | --root, day, hour | day=D/SEALED_DHH.ok | empty mark file | 0 | exists, else refusal | the recorder |
| aggTrade hour | --root | day=D/aggTrade/hour=HH.parquet | parquet | about 305k rows at 16Z | exists, else refusal | the recorder |
| trade hour | --root | day=D/trade/hour=HH.parquet | parquet | similar | exists, else refusal | the recorder |
| late files | --late | day=D/{aggTrade,trade}/hour=HH.late_by_STAMP.parquet | parquet | small | counted by name pattern; read only on --late | the recorder |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| one line | stdout | text line (ask: "it prints one line") | day hour made caught missed pct late late_files | Scribe |
### 5.3 Time
No time column is read. The hour is the file's hour, UTC, as the recorder cut it by trade time T (ask Data it reads). The next hour is never read (decisions.toml, the hour on each side), so nothing after the hour is used.
### 5.4 Empty values and refusals
| case | word | never |
|---|---|---|
| hour not sealed | unknown: hour not sealed, exit 2 | a number |
| a hour file missing | unknown: missing FILE, exit 2 | a number |
| bad day or hour | unknown: bad argument WHAT, exit 2 | a number |
| no aggregates of the symbol | unknown: no SYMBOL aggregates in the hour, exit 2 | pct of 0 |
| an aggregate id with differing f or l | unknown: aggregate A differs between rows, exit 3 | a number |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 arguments | parse_args, check_day, check_hour: --root --symbol day hour --late | argv | checked day, hour, paths | no path or symbol in code (R7, R13) |
| L2 readers | read_symbol_rows, ids, late_paths | L1 paths | symbol rows of the needed columns, as stored | read only, columns= and symbol filter |
| L3 compute | unique_aggregates, made_count, caught_count, pct_of | L2 arrays | numbers | one definition each (6.3) |
| L4 writer | format_line | L3 | the line | prints only |
| L5 entry | count_hour (gate, read, count), main (print, exit), class Unknown (refusal line and exit code) | argv | exit 0, 2 or 3 | refuses before any number |
### 6.2 Components
```
main -> parse_args -> count_hour: check_day, check_hour, gate (seal mark, files)
     -> read_symbol_rows on aggTrade (+ late_paths on --late) -> ids -> unique_aggregates -> made_count
     -> read_symbol_rows on trade (+ late) -> ids -> caught_count (sorted f, running max of l, searchsorted)
     -> format_line (pct_of) -> print; an Unknown raised anywhere prints its line and returns its exit code
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs |
|---|---|---|---|
| made | made_count | trades | unique a with f, l: sum of l - f + 1 |
| caught | caught_count | trades | unique t; a t counts when the aggregate with the largest f <= t has l >= t |
| missed | format_line | trades | made - caught |
| pct | pct_of | percent | 100 * caught / made, one decimal |
| late_files | late_paths | files | hour=HH.late_by_*.parquet beside the hour in aggTrade/ |
### 6.4 Processes, threads and limits
One process, no threads. The keeper's limit is the stop.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code |
|---|---|---|
| unsealed hour, missing file, bad argument, no aggregates | prints the unknown line, no number | 2 |
| aggregate with differing f or l | prints the unknown line | 3 |
| done | prints the line | 0 |
### 6.6 Speed and memory design
Each file read once with ParquetFile.read(columns=...) and the symbol rows kept with pyarrow.compute; unique ids with numpy; the range test sorts the aggregates by f once and uses numpy searchsorted over all t in one call, no row loop (B3 libraries row). Aggregate ranges do not overlap, since trade ids are sequential (B3 outside row).
### 6.7 Same output every time
No wall clock, no random; the line depends only on the files and arguments.
### 6.8 Extension
N/A: one job, one line; a new measure is a new tool.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| run (the only one) | counts one sealed hour | the command below | nothing | 0, 2, 3 |
check, units, read, submit: N/A, the keeper runs the tests (testlab/k test).

The card's one command, word for word:

testlab/.venv_analysis/bin/python -B testlab/tools/btc_catch_rate/src/btc_catch_rate.py --root ROOT --symbol SYMBOL DAY HOUR [--late] (ask: Design "Steps inside the tool" 1; Scribe's call is --root ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed --symbol BTCUSDT 20261207 16. No symbol, day, hour or path is written in the code, R7 and R13, Design "Generic")

Files of src/: src/btc_catch_rate.py (the only file).
### 7.2 Files other tools read
The printed line, format in answers.toml output_row; a change goes through a new keeper step.
### 7.3 TOOL.json
N/A: the lab's tools are listed by the keeper at B8 (register).

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where |
|---|---|---|
| Python | testlab/.venv_analysis | the lab env |
| numpy, pyarrow 25.0.0 | as installed | the lab env (B3 libraries row) |
### 8.2 Code rules
docs/CODING.md and the lab hook; pyright and ruff clean at B7 level 1; run with -B; docstrings name inputs, outputs, refusals.
### 8.3 Shared code and copies
N/A: no shared reader exists (B3 shared_base row); nothing copied.

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/btc_catch_rate/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/btc_catch_rate.py   the code (B7)
  tests/                  the tester's
```
### 9.2 Outside the home
N/A: it writes nothing outside or inside the home.

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --root | sealed folder | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed | yes |
| --symbol | symbol | BTCUSDT | yes |
| day | UTC day YYYYMMDD | 20261207 | yes |
| hour | 0-23 | 16 | yes |
| --late | read late files too | off | no |

## 11. Running it on the Mac
### 11.1 Runner job
N/A: Scribe runs it as one command (answers.toml command).
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
Written by the tester at T2 from answers.toml; the builder does not read tests/ before B7.
### 12.2 Proof of meaning
The lab owner's pyarrow recount (ruling 1): 14Z made 770580 caught 768441; 16Z made 702565 caught 307460; the tester recounts with its own code.
### 12.3 Guards
| guard | how |
|---|---|
| paths | no machine path or symbol in src (R7, R13), level 1 |
| type check | pyright at B7 |
| mutants | the keeper's mutant run at T3 |
| same output | re-run test |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
Measured by the tester with time on 20261207 16Z (design Speed budget).

## 13. Release and install
N/A here: the keeper's B8 register step and the owner's release; the template's home_v1.py steps are not this lab's.

## 14. Operations
### 14.1 Watching it
The exit code and line in Scribe's hourly check.
### 14.2 Failure modes
| failure | seen | what to do |
|---|---|---|
| hour not sealed | exit 2, unknown line | wait for the seal mark |
| file missing | exit 2, names the file | Scribe reports it |
| differing aggregate | exit 3 | Scribe reports it to the recorder's owner |
### 14.3 Runbook
The answers.toml command with the day and hour.

## 15. Safety
Reads only the two hour files, their late files on --late, and the seal mark's existence; writes nothing; never changes raw data.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | request, design, ruling 1 |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml | the contract |
| decisions.toml | every decision with its source |

## 17. Decisions
| id | decision | source |
|---|---|---|
| D1 | late files not read by default; --late reads them on both sides; late_files always printed | design Meanings decided 1 |
| D2 | caught counts only t inside a kept [f, l] | design Meanings decided 2 |
| D3 | each side is its own hour file; the next hour is never read | design Meanings decided 3 |
| D4 | pct one decimal, missed printed exactly | design Meanings decided 4 |
| D5 | made from the symbol's aggregates, each a once; a differing repeat gives exit 3 | design step 3 |
| D6 | the unknown lines and exit 2 for the gates and made = 0 | design steps 2 and 5 |
All in decisions.toml, each with its ASK.md line as source.

## 18. Words used
| word | means |
|---|---|
| sealed hour | an hour whose SEALED_DHH.ok mark exists |
| aggregate | one aggTrade row: a, with first and last trade ids f and l |
| made | trades in the kept aggregates, sum of l - f + 1 |
| caught | unique trade ids t inside some kept aggregate |
| late file | hour=HH.late_by_STAMP.parquet beside the hour |

## 19. Risks, open questions, what to revisit
| item | kind | when decided | who |
|---|---|---|---|
| exact stored types of a, f, l, t (int64 assumed) are read from the real_sample schema at B7 | question | B7 | builder |
| trades of an aggregate stamped late in hour H that sit in H+1's trade file count as missed; the tester measures how many on a lossless hour (design meaning 3) | risk | T2 | tester |
| a repeated a across the main and late files with different f or l: exit 3 as in step 3 | question | B7 judge | judge |
| memory peak not measured | revisit | T3 | tester |
| whether Scribe's sandbox may run testlab/.venv_analysis (design meaning 6) | question | lab owner | lab owner |

## 20. Release checklist
- [ ] Every section filled or N/A with its reason
- [ ] Every requirement has a passing test (B7, T3)
- [ ] Guards pass, mutants caught (T3)
- [ ] Real 20261207 14Z and 16Z runs match Examples 1 and 2
- [ ] Speed within section 3.2
- [ ] Registered at B8
